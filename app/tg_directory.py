"""Telegram groups and their members (owner 2026-12-03: «صفحة تنزل فيها أسماء المجموعات كلها وأسماء المشتركين»).

Telegram does NOT let a bot list a group's members. What we can know:
- every group the bot hears from (any message, join/leave notice), from existing alert/linked-group rows too;
- per group: total member count and the admins (getChatMemberCount / getChatAdministrators, on «تحديث»);
- every person who writes in a group, joins it or leaves it (seen by the webhook from now on).
So the page shows «known X of Y» per group, and the list fills up as people write.
"""
import json

from .telegram_service import _api


def ensure(c):
    c.execute('''CREATE TABLE IF NOT EXISTS tg_chats(
      chat_id TEXT PRIMARY KEY, title TEXT, type TEXT, member_count INTEGER,
      bot_status TEXT, error TEXT, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      last_seen TEXT, checked_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS tg_chat_members(
      chat_id TEXT NOT NULL, user_id TEXT NOT NULL, name TEXT, username TEXT, is_bot INTEGER NOT NULL DEFAULT 0,
      status TEXT NOT NULL DEFAULT 'member', first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, last_seen TEXT,
      PRIMARY KEY(chat_id, user_id))''')


def _name(u):
    return ' '.join(x for x in (u.get('first_name'), u.get('last_name')) if x).strip() or u.get('username') or str(u.get('id'))


def _chat(c, chat_id, title=None, kind=None, seen=True):
    c.execute('''INSERT INTO tg_chats(chat_id,title,type,last_seen) VALUES(?,?,?,CASE WHEN ? THEN CURRENT_TIMESTAMP END)
      ON CONFLICT(chat_id) DO UPDATE SET title=COALESCE(excluded.title,title), type=COALESCE(excluded.type,type),
      last_seen=COALESCE(excluded.last_seen,last_seen)''', (str(chat_id), title or None, kind or None, 1 if seen else 0))


def _member(c, chat_id, u, status=None, seen=True):
    if not u or u.get('id') is None:
        return
    # status only moves when Telegram tells us (join/leave/admin list); a message keeps the current one, but a «left»
    # person who writes again is back.
    c.execute('''INSERT INTO tg_chat_members(chat_id,user_id,name,username,is_bot,status,last_seen)
      VALUES(?,?,?,?,?,?,CASE WHEN ? THEN CURRENT_TIMESTAMP END)
      ON CONFLICT(chat_id,user_id) DO UPDATE SET name=excluded.name, username=COALESCE(excluded.username,username),
      status=COALESCE(?, CASE WHEN status='left' THEN 'member' ELSE status END),
      last_seen=COALESCE(excluded.last_seen,last_seen)''',
              (str(chat_id), str(u['id']), _name(u), u.get('username'), 1 if u.get('is_bot') else 0, status or 'member',
               1 if seen else 0, status))


def observe(c, msg):
    """Called by the webhook for every group message. Never raises."""
    try:
        chat = msg.get('chat') or {}
        if chat.get('type') not in ('group', 'supergroup') or chat.get('id') is None:
            return
        cid = chat['id']
        ensure(c)
        _chat(c, cid, chat.get('title'), chat.get('type'))
        if msg.get('new_chat_title'):
            c.execute('UPDATE tg_chats SET title=? WHERE chat_id=?', (msg['new_chat_title'], str(cid)))
        if msg.get('left_chat_member'):
            _member(c, cid, msg['left_chat_member'], 'left')
        for u in msg.get('new_chat_members') or []:
            _member(c, cid, u, 'member')
        if msg.get('from') and not msg.get('left_chat_member'):
            _member(c, cid, msg['from'])
    except Exception:
        pass


def seed(c):
    """Groups and people already known from the linked groups and the «تنبيه» alerts (before this page existed)."""
    ensure(c)
    for r in c.execute("SELECT chat_id,COALESCE(telegram_title,name) t FROM telegram_groups WHERE chat_id IS NOT NULL AND chat_id<>''").fetchall():
        _chat(c, r['chat_id'], r['t'], seen=False)
    try:
        rows = c.execute('SELECT chat_id,group_title,author_telegram_id,author_name FROM telegram_alerts').fetchall()
    except Exception:
        rows = []
    for r in rows:
        _chat(c, r['chat_id'], r['group_title'], seen=False)
        if r['author_telegram_id']:
            c.execute('INSERT OR IGNORE INTO tg_chat_members(chat_id,user_id,name) VALUES(?,?,?)',
                      (str(r['chat_id']), str(r['author_telegram_id']), r['author_name']))


def refresh(c, api=_api):
    """Ask Telegram for each group's title, member count and admins. Returns (ok, failed)."""
    seed(c)
    ok = failed = 0
    for g in c.execute('SELECT chat_id FROM tg_chats').fetchall():
        cid = g['chat_id']
        info = api('getChat', {'chat_id': cid})
        if not info.get('ok'):
            err = str(info.get('error') or '')
            gone = any(x in err for x in ('kicked', 'not found', 'not a member', 'upgraded'))
            c.execute("UPDATE tg_chats SET bot_status=?,error=?,checked_at=CURRENT_TIMESTAMP WHERE chat_id=?",
                      ('removed' if gone else 'error', err[:300], cid))
            failed += 1
            continue
        res = info.get('result') or {}
        count = (api('getChatMemberCount', {'chat_id': cid}).get('result'))
        c.execute("UPDATE tg_chats SET title=COALESCE(?,title),type=COALESCE(?,type),member_count=COALESCE(?,member_count),"
                  "bot_status='in',error=NULL,checked_at=CURRENT_TIMESTAMP WHERE chat_id=?",
                  (res.get('title'), res.get('type'), count if isinstance(count, int) else None, cid))
        admins = api('getChatAdministrators', {'chat_id': cid})
        for m in admins.get('result') or []:
            _member(c, cid, m.get('user') or {}, 'creator' if m.get('status') == 'creator' else 'admin', seen=False)
        ok += 1
    return ok, failed


def page_data(c):
    seed(c)
    linked = {str(r['telegram_chat_id']): r['name'] for r in
              c.execute("SELECT name,telegram_chat_id FROM employees WHERE telegram_chat_id IS NOT NULL AND telegram_chat_id<>''")}
    groups = []
    for g in c.execute('SELECT * FROM tg_chats ORDER BY COALESCE(title,chat_id)').fetchall():
        people = [dict(m, employee=linked.get(m['user_id'])) for m in c.execute(
            "SELECT user_id,name,username,is_bot,status,last_seen FROM tg_chat_members WHERE chat_id=? "
            "ORDER BY status='left', CASE status WHEN 'creator' THEN 0 WHEN 'admin' THEN 1 ELSE 2 END, name", (g['chat_id'],))]
        groups.append(dict(g, members=people, known=sum(1 for m in people if m['status'] != 'left')))
    return {'groups': groups}


if __name__ == '__main__':  # self-check: python -m app.tg_directory
    import sqlite3
    c = sqlite3.connect(':memory:'); c.row_factory = sqlite3.Row
    c.execute('CREATE TABLE telegram_groups(chat_id TEXT, telegram_title TEXT, name TEXT)')
    c.execute('CREATE TABLE employees(name TEXT, telegram_chat_id TEXT)')
    c.execute("INSERT INTO employees VALUES('سامر','7')")
    g = {'id': -100, 'type': 'supergroup', 'title': 'الصالة'}
    observe(c, {'chat': g, 'from': {'id': 7, 'first_name': 'Samer'}, 'text': 'hi'})
    observe(c, {'chat': g, 'from': {'id': 7, 'first_name': 'Samer'}, 'new_chat_members': [{'id': 8, 'first_name': 'Ali'}]})
    observe(c, {'chat': g, 'from': {'id': 8, 'first_name': 'Ali'}, 'left_chat_member': {'id': 8, 'first_name': 'Ali'}})
    fake = {'getChat': {'ok': True, 'result': {'title': 'الصالة 2', 'type': 'supergroup'}}, 'getChatMemberCount': {'ok': True, 'result': 12},
            'getChatAdministrators': {'ok': True, 'result': [{'status': 'creator', 'user': {'id': 9, 'first_name': 'Boss'}}]}}
    assert refresh(c, lambda m, p: fake[m]) == (1, 0)
    d = page_data(c)['groups'][0]
    assert (d['title'], d['member_count'], d['known']) == ('الصالة 2', 12, 2), d
    assert [(m['name'], m['status'], m['employee']) for m in d['members']] == [('Boss', 'creator', None), ('Samer', 'member', 'سامر'), ('Ali', 'left', None)], d['members']
    print('ok')
