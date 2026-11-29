"""Alert card in the bot (owner 2026-11-29): «🛠 آلية الحل» and «👤 المسؤول» (own name list with search and «إضافة اسم»;
default = the author of the alerted message)."""


class FakeM:
    def __init__(self):
        self.out = []

    def send(self, chat, text, **kw):
        self.out.append((chat, text, kw.get('reply_markup')))
        return {'ok': True}


def test_alert_resolution_and_people(env, monkeypatch):
    import app.alerts as al
    import app.telegram_service as ts
    monkeypatch.setattr(ts, 'answer_callback', lambda *a, **k: None)
    c = env['m'].connect()
    al.migrate(c)
    emp = c.execute('SELECT * FROM employees WHERE id=?', (env['ids']['بوس'],)).fetchone()
    c.execute("INSERT INTO tasks(task_code,employee_id,title,priority,status,source) VALUES('ALERT-T',?,'تنبيه تجربة','عادي','جديدة','telegram_alert')", (emp['id'],))
    tid = c.execute('SELECT last_insert_rowid()').fetchone()[0]
    c.execute("INSERT INTO telegram_alerts(chat_id,message_id,task_id,reporter_employee_id,author_name,group_title,message_text) VALUES('-5',77,?,?,'خالد','فرع','نص')", (tid, emp['id']))
    m, chat = FakeM(), emp['telegram_chat_id']
    kb = str(al.keyboard(tid, 'جديدة'))
    assert f'alert:{tid}:res' in kb and f'alert:{tid}:who' in kb
    cb = lambda data: {'id': 'x', 'data': data, 'from': {'id': chat}}
    pending = lambda: c.execute('SELECT * FROM telegram_pending_actions WHERE chat_id=?', (chat,)).fetchone()

    assert al.current_assignee(c, tid) == 'خالد'  # default: the message author
    assert al.callback(c, cb(f'alert:{tid}:who'), emp, m)
    assert 'خالد' in m.out[-1][1]
    # add a name, it becomes the responsible person and joins the list
    al.callback(c, cb(f'alert:{tid}:add'), emp, m)
    assert al.pending_text(c, m, chat, emp, pending(), 'أبو سامر')
    assert al.current_assignee(c, tid) == 'أبو سامر'
    # search finds it and its button sets it
    al.callback(c, cb(f'alert:{tid}:find'), emp, m)
    al.pending_text(c, m, chat, emp, pending(), 'سامر')
    btn = m.out[-1][2]['inline_keyboard'][0][0]
    assert btn['text'] == 'أبو سامر' and btn['callback_data'].startswith(f'alert:{tid}:set:')
    # resolution
    al.callback(c, cb(f'alert:{tid}:res'), emp, m)
    al.pending_text(c, m, chat, emp, pending(), 'عدّينا الصندوق من جديد')
    assert c.execute('SELECT resolution FROM telegram_alerts WHERE task_id=?', (tid,)).fetchone()[0] == 'عدّينا الصندوق من جديد'
    assert pending() is None
    # leave the shared database as found (test_alerts expects only its own alerts)
    c.execute('DELETE FROM telegram_alerts WHERE task_id=?', (tid,))
    c.execute('DELETE FROM tasks WHERE id=?', (tid,))
    c.close()
