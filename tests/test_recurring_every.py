"""Recurring rules (owner 2026-11-29): «كل N يوم», chosen weekdays, and a rule keeps creating tasks even after the
previous one was marked done."""
from datetime import datetime, timedelta
from conftest import client


def _run_on(env, day):
    import app.workers as w
    real = w.datetime

    class Fake(real):
        @classmethod
        def now(cls, tz=None):
            return day
    w.datetime = Fake
    try:
        w.process_recurring()
    finally:
        w.datetime = real


def _count(env, rid):
    c = env['m'].connect()
    try:
        title = c.execute('SELECT title FROM recurring_tasks WHERE id=?', (rid,)).fetchone()[0]
        return c.execute("SELECT COUNT(*) FROM tasks WHERE title=? AND source='recurring'", (title,)).fetchone()[0]
    finally:
        c.close()


def test_every_n_days_weekdays_and_persistence(env):
    boss, emp = client(env, 'boss'), env['ids']['موظف آخر']
    r = boss.post('/api/recurring', json={'title': 'جرد كل يومين', 'employee_id': emp, 'recurrence_type': 'يومي',
                                          'run_time': '00:00', 'every_n': 2, 'days': '0,1,2,3,4,6', 'workdays_only': False})
    assert r.status_code == 200, r.text
    rid = r.json()['id']
    row = next(x for x in boss.get('/api/recurring').json() if x['id'] == rid)
    assert row['every_n'] == 2 and row['days'] == '0,1,2,3,4,6'
    today = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
    days = [today + timedelta(days=i) for i in range(8)]
    for d in days:
        _run_on(env, d)
        # mark every created task done: the rule must go on regardless
        c = env['m'].connect()
        c.execute("UPDATE tasks SET status='تم',completed_at=CURRENT_TIMESTAMP WHERE source='recurring' AND title='جرد كل يومين'")
        c.close()
    expected = sum(1 for i, d in enumerate(days) if i % 2 == 0 and (d.weekday() + 1) % 7 != 5)  # Friday skipped
    assert _count(env, rid) == expected and expected >= 3


def test_bad_values_refused(env):
    boss, emp = client(env, 'boss'), env['ids']['موظف آخر']
    base = {'title': 'x', 'employee_id': emp, 'recurrence_type': 'يومي', 'run_time': '09:00'}
    assert boss.post('/api/recurring', json={**base, 'every_n': 400}).status_code == 400
    assert boss.post('/api/recurring', json={**base, 'days': '9'}).status_code == 400
