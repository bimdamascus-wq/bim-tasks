"""Old addresses of the retired /v2 interface (2026-11-23 .. 2026-11-29). Its pages duplicated the main ones, so they
were merged into them; these redirects keep bookmarks and the installed app working."""
from __future__ import annotations
from fastapi.responses import RedirectResponse
from .main import app

MOVED = {'/v2': '/', '/v2/tasks': '/tasks', '/v2/alerts': '/alerts', '/v2/team': '/my-team',
         '/v2/recurring': '/recurring', '/v2/reports': '/team-performance', '/v2/settings': '/settings'}


def _go(target):
    return lambda: RedirectResponse(target, status_code=307)


for _old, _new in MOVED.items():
    app.add_api_route(_old, _go(_new), methods=['GET'], include_in_schema=False)
