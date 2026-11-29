"""One home page (2026-11-29): the old / and the /v2 home merged. /v2 addresses redirect, login lands on /,
a supervisor sees the home limited to their team, an employee goes to /my-work."""
from conftest import client


def test_v2_addresses_redirect(env):
    boss = client(env, 'boss')
    for old, new in (('/v2', '/'), ('/v2/tasks', '/tasks'), ('/v2/alerts', '/alerts'), ('/v2/team', '/my-team'),
                     ('/v2/recurring', '/recurring'), ('/v2/reports', '/team-performance'), ('/v2/settings', '/settings')):
        r = boss.get(old, follow_redirects=False)
        assert r.status_code == 307 and r.headers['location'] == new, old


def test_login_lands_on_one_home(env):
    r = client(env).post('/login', data={'username': 'samer', 'password': 'Team-Pass-2026x'}, follow_redirects=False)
    assert r.headers['location'] == '/'
    r = client(env).post('/login', data={'username': 'member', 'password': 'Team-Pass-2026x'}, follow_redirects=False)
    assert r.headers['location'] == '/my-work'


def test_home_by_role(env):
    boss, samer, member = client(env, 'boss'), client(env, 'samer'), client(env, 'member')
    assert boss.get('/').status_code == 200 and samer.get('/').status_code == 200
    assert member.get('/', follow_redirects=False).headers['location'] == '/my-work'
    all_ = boss.get('/api/v2/dashboard?scope=all').json()
    mine = samer.get('/api/v2/dashboard?scope=all').json()
    assert 'alerts' in all_ and 'alerts' in all_['stats']
    assert mine['stats']['open'] <= all_['stats']['open']
    assert {m['id'] for m in mine['team']} <= {m['id'] for m in all_['team']}
    assert member.get('/api/v2/dashboard').status_code == 403
