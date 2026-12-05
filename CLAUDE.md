# BIM Tasks — notes for whoever changes this code

Task management system for BIM Damascus. FastAPI + SQLite (WAL), Arabic RTL UI.
The owner talks in Syrian Arabic; answer in the same dialect.

## Production server (Windows, not reachable from here)
- Root: `C:\BIM_Tasks\Server` (moved by the owner 2026-12-01; was `C:\BIM_Tasks_Server`), test copy `C:\BIM_Tasks\Test`,
  backups `C:\BIM_Tasks\Backups`. Python venv at `.venv\Scripts\python.exe`
- Two processes of the same app sharing one SQLite file:
  - LAN gateway `0.0.0.0:8797`, scheduled task **`\BIM Tasks\LAN`** (inside the "BIM Tasks" folder — plain `LAN` does not exist) → `RUN_LAN.cmd`
  - External gateway `127.0.0.1:8798`, scheduled task **`BIM Tasks External 8798`** → `RUN_EXTERNAL.cmd`; reached through a tunnel at https://task.bimdamascus.com
- Other tasks: `\BIM Tasks\Backup Hourly`, `\BIM Tasks\Backup Daily Full`, `BIM_Tasks_Full_Google_Sheets_Sync`
- Workers (Telegram queue, reminders, backups) run only in the LAN process.
- Secrets live only in the server's `.env` (see `.env.example`). Never commit `.env` or `data/`.

## How updates reach the server
The owner does not run git on the server. Every change ships as a self-installing zip:
`deploy/<update>/` (installer) + `payload/` (changed files, same paths as the server root) + `wheels/` for new dependencies.
The owner extracts it on the server and runs the `.cmd` as administrator.

Build every update with the generic installer (`deploy/installer/`), never a hand-written one:
```
python deploy/build_update.py <name> main "<Arabic title>" --check <route that only the new code has>
```
It ships the git diff between `main` (= what the server runs) and HEAD, refuses to run twice, and rolls back on failure.
`--check` is optional: every package carries `app/release.json` (commit), and the installer requires each port's
`/api/release-health` to report that commit and its own gateway (8797 `lan`, 8798 `external`, 8799 `test`).

Staging copy: `TEST_COPY_CREATE.cmd` (server root, double-click as admin) builds/refreshes `C:\BIM_Tasks_Test`
on `127.0.0.1:8799` from the live data (`tools/make_test_copy.ps1` + `.py`). The copy has no Telegram token, no Sheet
secret/URL, no off-site backup settings, its own backup dir, login confirmation off, and `BIM_GATEWAY=test` (no workers).
`RUN_TEST.cmd` refuses to start without `TEST_COPY.txt`. Every package also has `INSTALL_TO_TEST.cmd`
(= `install.ps1 -Test`): try it there first. The real installer and the test one never stop each other's processes.
Work on a branch; merge into `main` only after the owner confirms the install succeeded.

Lessons from the first install (2026-10-31), keep them in every installer:
- Use the real task names above; fall back to `RUN_LAN.cmd` / `RUN_EXTERNAL.cmd` if a task is missing.
- Stop by matching `uvicorn` + `app.main:app` in the process command line, not the root path (the venv launcher spawns a child python without it). Wait until ports 8797/8798 are free.
- After starting, verify the NEW code answers (hit a route that only exists in the new version), not just `/health`.
- Refuse to run twice over a half-finished install: a second run backs up already-updated files and ruins the rollback copy.
- Windows PowerShell 5.1: save `.ps1` as UTF-8 with BOM (Arabic text), use `$ErrorActionPreference='Continue'` (pip writes to stderr), and tell the user not to click inside the console (QuickEdit freezes it).
- Prefer giving the owner a double-click file over commands to paste.

## Access model
`app/access.py` is the single source of truth: roles (admin, deputy, supervisor = "المسؤول", employee; viewer is hidden legacy),
the permission matrix, per-user override ceilings, supervisor team scope, page→permission table and public paths.
`main.auth_guard` enforces default-deny plus the page table on every request; routes also call `need()`.
Do not grant permissions by editing `role_permissions` in the DB — `seed()` rewrites it from `access.py` on every start.

## Tests
`python -m pytest tests -q` — runs against a temporary copy, never touches `data/`.
Known pre-existing issue: on a completely empty database `delegation.py` reads `settings` at import time and fails; tests call `init_db()` first.

## Deployment log
- 2026-10-31: security update installed on the server with `deploy/security_update` (v2). Repository `main` matches the server code.
- 2026-10-31: update `telegram_backup` (branch `next-update`, package built with `deploy/build_update.py`) given to the owner.
  Owner confirmed it is installed; merged into `main`. Still ask whether the daily backup file arrives on Telegram.

- 2026-10-31: update `gateway_staging` installed 11:07 (status report: 8797 lan+workers, 8798 external no workers,
  8799 test copy, all on commit 22e9f34). `main` fast-forwarded to 22e9f34 = server code.
  Off-site backup to Telegram ran OK at 10:33 (manual, 1 part); first automatic run is 02:00 — ask whether it arrived.
- Status tool: `tools/check_status/` (shipped to the server from package `code_split` on; installer puts a desktop shortcut "تقرير حالة BIM" that runs as administrator; before that: zip it, owner runs `CHECK_STATUS.cmd`, pastes the report). Read-only, no secrets.
  On Windows each uvicorn shows twice (venv launcher + Python313 child) — normal. Task "Last Result 267009" = still running — normal.
- Pending on the branch, not shipped yet: fix for `/api/shift-test` (500, seen in server-lan.err.log).
- Pending on the branch: `full_sync/RUN_FULL_SYNC.cmd` ended with `pause`, so the scheduled run (SYSTEM, no one to press a key)
  never ended; the next 5-minute run was refused (Last Result 0x800710E0). Removed. The sheet still looked fine because the
  app pushes each change instantly (`_try_instant_sheet_push`); the full sync is the catch-up. After install, the status
  report should show that task "Ready" with Last Result 0 between runs.
- Owner confirmed: manual Telegram backup file arrived. Still ask about the automatic 02:00 one.
- 2026-10-31 (session 2): package `fixes_tests` (commit 5123848, branch `claude/confident-darwin-2zs0qr`, base 22e9f34)
  given to the owner with `BIM_Check_Status.zip` — NOT yet confirmed installed. Contains the shift-test fix, the
  RUN_FULL_SYNC pause fix, group tasks in shift-start/end messages (open item 5), the pytest gate in build_update.py,
  failed Telegram rows in the status report (open item 6), and a note of how the Sheet sends its secret.
  Apps Script code is not in the repo: the status report's "[google sheet -> server ...]" section shows whether
  `?secret=` is still used. Only if it is, ask the owner to paste the Apps Script (secret value removed) and give exact lines.
- 2026-10-31 13:23: owner installed `fixes_tests` (report 13:47: 8797 lan+workers, 8798 external, both commit 5123848).
  Not merged into `main` yet: the report crashed (cp1252 stdout + Arabic employee name, fixed) before the failed-Telegram
  and Sheet-secret sections. Full sync task showed Running + Last Result 0x800710E0 (a run was refused because one was
  still running): either an old instance started before the install still waits on the removed `pause`, or a run takes
  longer than 5 minutes. Report now lists sync processes with start times and the last SUMMARY_*.json runs to tell which.
  The 02:00 off-site backup has not had a chance yet: `telegram_backup` was installed 10:31, first automatic run 2026-11-01 02:00.
- Report 13:50 answered all three:
  * Full sync stuck: `cmd.exe` pid 2052 started 07:57:05 = the last pre-install run (finished 08:01, then sat on `pause`).
    Given the owner `deploy/fix_sheet_sync/` (kills sync processes older than 20 min). Runs take 4-11 min on a 5-minute
    schedule, so an occasional 0x800710E0 ("already running, refused") is expected even when healthy; judge by SUMMARY_*.json.
  * Failed Telegram rows #6/#7 (2026-10-29 13:00, "timed out" / "getaddrinfo failed", 5 tries over 26 min): the server had
    no internet/DNS then. Not a code fault; nothing changed.
  * The Apps Script ALREADY sends `X-BIM-Sync-Secret` (header seen 13:50 on /api/sync/tasks-page, `?secret=` not seen).
    No Apps Script change needed. Remove `?secret=` in package 2 once a later report still shows it "not seen yet".
- Report 14:33: stuck sync gone; runs 13:57 OK (11 min), 14:12 FAILED ("read operation timed out" = 45 s urlopen),
  14:27 running. NEW: 98 duplicate-notification pairs on 2026-10-31 (none at 13:50), and synced rows jumped
  1865 -> 2977 in 30 min (task_events 130->353, audit_logs 462->616, sync_events 257->411, notifications 143->212,
  task count unchanged 310). Cause unknown yet; report now breaks duplicates and activity down per task/kind/source.
  Full sync uploads every table in full every 5 min in batches of 20 — it cannot keep up as log tables grow.
  Proposal for package 2 (owner decision): hourly schedule and/or no log tables / incremental upload.
  Owner: the team was working in the system at that time. Package 1 diff touches no task-notification code
  (only `_sync_auth` and the shift lists in workers). Install confirmed -> `main` fast-forwarded (server = 5123848).
  Still read the duplicate breakdown in the next report; normal work (assign then edit) can produce pairs.

- 2026-10-31 (session 3): package `code_split` (commit 6db03f1, branch `claude/new-session-j9yp8h`, base 5123848)
  given to the owner — NOT yet confirmed installed, NOT merged into `main`. Contents:
  * Full sync: `audit_logs`, `task_events`, `sync_events`, `notifications` send only rows with id > last id accepted
    (`sync_full_logs/incremental_state.json`); full upload once a day (first run after 03:00, or `--full`); lock file
    `sync_full_logs/sync.lock` (overlap exits 0, stale > 30 min ignored). `shift_dispatch_log`/`group_dispatch_log`
    stay FULL on purpose: workers UPDATE and DELETE their rows (the session-3 plan wrongly called them append-only).
  * Status tool moved to `tools/check_status/` (ships to the server); installer makes a common-desktop shortcut
    "تقرير حالة BIM" with the Run-as-administrator flag. Report shows sync mode, incremental state and lock.
  * `app/main.py` split into `app/routes_*.py` (see "Code layout"). Dead code removed: 3 unused functions.
  * Tests: `tests/conftest.py` (shared `env`), `tests/test_routes_snapshot.py` + `tests/snapshots/routes.json`,
    `tests/test_full_sync.py`. 30 pass.
  * `?secret=` NOT removed: the report only stores the last time each way was seen, so a Sheet function that still
    uses `?secret=` but did not run between 13:23 and 14:33 would look "not seen". Remove it in the next package
    if the post-install report (a full working day later) still says "not seen yet".

- Report 15:09 (2026-10-31): `code_split` installed 15:05, 8797 lan+workers and 8798 external both on 6db03f1.
  `main` fast-forwarded to fcba200 (= 6db03f1 + docs). First new sync run 15:07 = mode full (no state yet), lock
  present while it runs; old full runs took 11-19 min with 2 timeouts. Next report must show mode=incremental runs.
  `?secret=` still not seen (header seen 15:09). 02:00 off-site backup: not yet due.
  Duplicates EXPLAINED: all 98 pairs = "إلغاء المهمة" to آية نسب, 2026-10-31 14:00-14:29 local; user "اية نسب" archived
  tasks from /manage (347 task_archive audits, 310 tasks exist). DELETE /api/tasks/{tid} was not idempotent and
  sends Telegram inside the request, so repeated clicks re-archived, re-logged and re-notified (3-6x per task).
  Fixed on the branch (already-archived -> no-op, test). Asked the owner whether that mass archive was intended.

- 2026-10-31 (session 3, cont.): owner confirmed the mass archive by آية نسب was on his request. Package
  `supervisor_tools` (commit c94b3e6, base 6db03f1, branch `claude/new-session-j9yp8h`) given — NOT yet confirmed:
  archive no-op fix; daily supervisor Telegram summary (`app/supervisor_summary.py`, LAN worker, default ON at 18:00,
  settings at the end of /shift-center); /team-performance (+ CSV, new permission `reports.team` for admin/deputy/
  supervisor); /my-team mobile page (tasks.edit). Merge into `main` only after the post-install report.

- Report 16:45 (2026-10-31): `supervisor_tools` installed 16:42; 8797 lan+workers, 8798 external, 8799 test all on
  c94b3e6. `main` fast-forwarded to the branch (2b50541 = c94b3e6 + docs + installer shortcut fix, not yet shipped).
  Desktop shortcut was NOT created by either install (owner: no icon) -> installer now saves it under an ASCII name
  and renames it, on public + current desktop; ships with the next package. Until then: tools\check_status\CHECK_STATUS.cmd.
  Sync incremental works: ~875 rows/run instead of ~3140, all SENT, no timeouts, task Ready/0. But a run still takes
  5-6 min (tasks 310 + task_reminders 310 + shift_dispatch_log 109 re-sent each time, ~7 s per 20-row batch), so with
  the lock it effectively runs every 10 min. Proposal (owner to decide): send only rows whose content hash changed.
  `?secret=` still not seen (header 16:44). First supervisor summary due 18:00 — ask tomorrow if it arrived.

- 2026-10-31 evening: owner chose mock-up option 1 (calm, side menu) but with BIGGER and BOLDER text (mock-up updated:
  sizes x1.2, base 17px/500). Package `sync_hash` (commit b14dee6, base c94b3e6) given — NOT yet confirmed: row-hash sync
  for non-log tables, status report shows `unchanged=`, installer shortcut fix. `?secret=` still NOT removed (waiting a
  full working day of reports). After install a run should take seconds and upload only changed rows.

- 2026-10-31 night: owner asked for this to be the LAST step. Package `new_look` (commit 7195f1f, base c94b3e6, so it also
  carries `sync_hash`'s files) given — NOT yet confirmed: `app/static/bim-final.css` loaded last on every page
  (option 1 look, bigger/bolder text, slate side menu). CSS only. The full rebuild of ~42 templates into 8 pages is
  NOT done and not planned: the owner is satisfied with the restyle; do it only if he asks again.

- Report 17:19 (2026-10-31): `sync_hash` installed 17:11 and `new_look` 17:18; 8797 lan+workers, 8798 external, 8799 test
  all on 7195f1f. `main` fast-forwarded. The 17:17 sync run is the first with row hashes (no hashes stored yet -> sends
  everything once, ~6 min, as designed); from the next run `unchanged=` should be ~880 and runs should take seconds.
  `?secret=` still not seen. Still open: 02:00 off-site backup, 18:00 supervisor summary, desktop icon appeared?

- 2026-10-31 night: owner rejected `new_look` ("only colours changed") and asked for a 100% new design keeping every
  button/option. Package `new_design` (commit e5d2668, base 7195f1f) given — NOT yet confirmed: server-rendered shell
  (base.html + app/shell_nav.py + bim-shell.js), one stylesheet `app/static/bim-ds.css`, new admin home/login markup,
  12 old CSS/JS files deleted. Old-vs-new browser comparison (admin/supervisor/employee, 38 pages): nothing missing.

- 2026-10-31 night: owner feedback on `new_design`: menu too wide/dark, wants colourful 3D icons, coloured boxes everywhere,
  tables with column lines and colours, /manage rows shorter with Arabic dates. Package `new_design2` (base 7195f1f, so it
  works whether or not `new_design` was installed) given — NOT yet confirmed. If he sends a picture of the 3D icons he made
  in another conversation, match `.ds-ico` in bim-ds.css to it.

- 2026-11-01: owner saw 3 options as real screenshots (https://claude.ai/artifact/6BjN9L4ZrpbfoZ9snVDPDo) and chose
  MODEL 2 "night". Package `night_design` (commit 1c96ea9, base 7195f1f; contains everything since: shell, bim-ds.css,
  Fluent 3D icons in app/static/icons3d, night block at the end of bim-ds.css) given — NOT yet confirmed.
  Supersedes `new_design`/`new_design2` (never confirmed). Contrast check script idea: walk each visible text node's
  ancestors to the first opaque background and flag ratio < 3 (watch `color(srgb …)` values, they are 0–1).

- 2026-11-01: CORRECTION — the owner's screenshot showed the TILES model (warm page, slim icon rail on the right, solid
  colour blocks); he called it "2" because the preview tabs read right-to-left. Night block removed; tiles block (from
  docs/design/model3_tiles.css + fixes) appended to bim-ds.css; Cairo served locally from fonts/BIMArabic.woff2; BIM logo
  shown WITHOUT any frame (owner). Package `tiles_design` (base 7195f1f) supersedes `night_design` (never confirmed).
  Contrast check on 37 pages: clean.

- 2026-11-01: owner confirmed the tiles design looks right after reopening the browser (stale cache was the cause).
  Chose side menu option A (150px rail, icon above label) + separated /my-team cards. Asset URLs now carry
  `?v={{ asset_v }}` (hash of bim-ds.css, bim-shell.js, bim-ui-v510.js; main.ASSET_V) and the service worker serves
  /static css/js network-first (cache bim-tasks-ds-3). Package `tiles_menu` (base 7195f1f) given — NOT yet confirmed.

- 2026-11-02: owner confirmed the automatic 02:00 off-site backup ARRIVED on Telegram (closed). Supervisor 18:00 summary
  not checked by him yet. `tiles_menu` install not confirmed yet. Owner asked for ONE big update in a NEW conversation:
  see docs/handoff/SESSION_7.md (filter icon, employee profile, merge task/Telegram/log/report pages into tabbed pages,
  notification bell, Kanban view, cleanup). Browser check scripts kept in docs/dev/.

## Code layout (since package `code_split`)
- big_update: merged pages/tab bar in `shell_nav.TABS`/`MERGED` (+ `base.html`), task views in `routes_pages.TASK_VIEWS`,
  bell in `app/inbox.py` (table `inbox_items`), profile in `app/employee_profile.py`. Table columns fit content: keep it.
- `app/main.py`: settings, app object, middleware, shared helpers (auth/session, Telegram task texts, Sheet push).
  Route modules `app/routes_{auth,pages,telegram,shifts,reports,employees,tasks,recurring,users,backup,sync}.py`
  import helpers `from .main import ...` and read run-time-changeable settings as `_main.X` (GATEWAY, RELEASE,
  PUBLIC_URL, COOKIE_SECURE, IPHONE_SECRET, TELEGRAM_WEBHOOK_SECRET, mfa_*). main.py imports every route module
  back, so `m.x` in the plugin modules (`register(app, m)`) and `from .main import x` keep working.
- New routes go in the matching `routes_*.py`. If you add a module, import it in main.py's routes block.
- `tests/test_routes_snapshot.py` pins every GET answer per role. A deliberate change: regenerate with
  `BIM_UPDATE_SNAPSHOT=1 python -m pytest tests/test_routes_snapshot.py -q` and say why in the commit.

## Open items
- DECIDED by the owner (2026-10-31): personal iPhone shortcut keys must work from outside the company, for every role,
  even roles without external login. That is why `iphone_accounts.eligible` has no gateway check — do not add one.
- Done in session 2 (package `fixes_tests`): workers no longer run in the external process, staging copy, group tasks
  in shift messages, shift-test 500, full-sync `pause`, failed-Telegram diagnosis (no internet on 2026-10-29).
- Sheet secret: Apps Script uses the `X-BIM-Sync-Secret` header (seen). Remove `?secret=` once a report after a full
  working day still shows "?secret= ... not seen yet" (was deferred from `code_split`).
- `code_split` installed and merged. Next report: check sync runs are mode=incremental and short; one full after 03:00.
- `supervisor_tools` installed and merged. Ask: did supervisors get the 18:00 summary? any complaints?
- Owner (2026-10-31): small updates ship SEPARATELY from the redesign. `sync_hash` waiting for install + report.
- Design: all look changes go in `app/static/bim-ds.css`; the menu is `app/shell_nav.py` (add new pages there).
- STANDING RULE (owner 2026-11-02): every table column is as wide as its longest cell, never wider (no width:100%
  spreading spare space); only the long text column may wrap. Applies to all current and future tables.
- `new_look` confirmed and merged. Remaining, all optional: drop `?secret=` (still unseen; harmless),
  remove the old stacked CSS layers once nothing needs them, rebuild pages only if the owner asks.
- Redesign mock-ups for approval: https://claude.ai/artifact/CnuJyxwEvGNBDeiTQdDCwY (3 options: 1 calm light + side menu,
  2 dark monitoring room, 3 big cards + top menu; each a manager dashboard + a phone screen; sample data). Waiting for
  the owner's choice. Next: drop `?secret=` (if still unseen) — see `docs/handoff/SESSION_5.md`.
- 02:00 off-site backup: arrived (owner, 2026-11-02).

## Roadmap agreed with the owner (2026-10-31) — session-by-session plan in `docs/handoff/SESSION_<n>.md` — phases 1–2 were done in another conversation, not in this repo
- Owner decision: all functional work first, redesign LAST (session 4). Session 3 = supervisor daily Telegram summary,
  team performance report, functional supervisor page — see `docs/handoff/SESSION_2.md`.
- Phase 3 (now last): rebuild pages in a new design. ~42 templates today → 8 pages: manager dashboard, tasks (list or board),
  task detail, team, recurring, reports, settings, supervisor page (built mobile-first).
  The earlier design is not available and the owner will not fetch it: make a mock-up for approval first.
- Phase 4: split `app/main.py` (~2700 lines) into clear modules, delete dead code (e.g. the stacked CSS layers
  bim-system-v510 / bim-theme-v63 / bim-v81 / premium-ui...), and run the tests automatically before every package
  (`build_update.py` should refuse to build if `pytest` fails).
- Recommended order (told the owner): one update per step, each tried with INSTALL_TO_TEST.cmd first:
  A) the pending small fixes + pytest gate in build_update; B) more tests on the pages/APIs that phase 3 will replace;
  C) split main.py with no behaviour change; D) new pages one or two at a time, old pages kept until the new ones are accepted;
  supervisor mobile page early because it is new, not a replacement.


## Session 7 (2026-11-02)
- Report 18:48: server = 9c2cf82 (`tiles_menu`) on 8797/8798; 8799 test copy not running (copy dated 2026-10-31 —
  refresh it with TEST_COPY_CREATE.cmd before INSTALL_TO_TEST). `main` fast-forwarded to 9c2cf82. `?secret=` never seen.
  Unknown python processes on ports 8080 and 8070 (started 11/01 17:27 and 11/02 09:39) — not ours, ask the owner.
- `big_update`: owner approved the preview (https://claude.ai/artifact/SRC7ewHzffx1xuE6H4apDg). cmp (boss/samer/emp1)
  and contrast clean. Package built: commit 4cde1b7, BASE 9c2cf82, branch `claude/modest-faraday-syi9e5`, no --check
  (new APIs answer 401 like missing routes; the commit check is the proof). NOT confirmed installed, NOT merged.
  Details and next steps: `docs/handoff/SESSION_8.md`.
  Deviations told to the owner: menu 36 -> 29 (only the requested merges); late bell once per task+due (not daily);
  Telegram/logs/reports tabs keep their old addresses (only /tasks-table and /manage redirect).
- 2026-11-03: owner asked why there is no "delete employee" (it existed only on /record-management) and whether a task
  can be archived from inside it (no). Package `delete_archive` (commit 6a5955a, BASE 4cde1b7 = big_update) given — NOT
  confirmed: delete button on /employees rows + profile (dialog: open-task count, optional handover, then reversible
  delete), archive button on /task/{id} (tasks.delete, warns about the Telegram cancel message). install.ps1 now stops
  if app\release.json on the system is not the package's base, so it cannot go on before big_update.
  tests/conftest.py runs the route snapshot first (shared DB). Install order for the owner: big_update, then delete_archive.
- Report 07:51 (2026-11-03): `big_update` installed 06:46 and `delete_archive` 07:51; 8797 lan+workers, 8798 external,
  8799 test all on 6a5955a. `main` fast-forwarded to the branch. `?secret=` refused: none (header seen 07:51). Sync OK
  (seconds per run). Off-site 02:00 backup OK. Owner tested: 4 employees created, 3 record deletes, 5 archives,
  12 reassignments. Port 8080 process gone; port 8070 python (cmd.exe parent) restarted 07:51:10 right after the install
  — not ours, still ask what it is. Test copy data still from 2026-10-31 (code updated there, data not refreshed).
- 2026-11-03: the port-8070 process is a copy of THIS app (check_status lists only `uvicorn` + `app.main:app`), run by the
  global Python313 under a cmd.exe, restarted 9 s after the install. Owner does not know it. Given `BIM_Check_Ports.zip`
  (tools/check_ports, read-only): parent chain, release-health of the extra port, scheduled tasks/startup/services,
  folders with app\main.py and which .env keys are set. Risk to check: with a bot token and no BIM_GATEWAY it runs the
  workers (duplicate Telegram reminders). Do NOT stop it before the report shows what it is.
- CORRECTION 2026-11-03 (check_ports report 07:56): 8070 is NOT ours — `C:\BIM_Hall_Shortages` ("hall-shortages" 1.2.0,
  task `\BIM Damascus\HallShortages`, loop in run_server.ps1, no .env/db). 8080 was `C:\نواقص الموردين` (task
  `\BIM Damascus\Server`, now Ready = stopped). Both are uvicorn `app.main:app`, so OUR installer's Stop-Bim stopped them on
  every install; 8070 restarted itself, 8080 stayed down after big_update. Fixed on the branch (match --port 8797|8798 /
  8799 only; check_status lists only our ports) — ships with the next package. Owner given RESTART_8080.cmd
  (schtasks /Run "\BIM Damascus\Server"), to use only if that system is still used.
  Other systems on this server (leave alone): Athar_Yawmi, BIM Damascus Shops, BIM Rent LAN HTTPS 8093, BIM ShamCash;
  python also listens on 8787/8788/8843/8092. Never stop python processes by name or by app.main alone.
- 2026-11-03: owner asked how task messages look on Telegram. Captured the real texts (run the app on demo data with
  low_level_send/edit_message/answer_callback patched; script idea in this session) and showed them:
  https://claude.ai/artifact/Ho4Xz3TBwSZ7u2Z1Y2XKCy. Issues found, NOT fixed yet (owner to decide): raw ISO dates
  ("2026-11-05T14:00") in `_telegram_task_text`, edit notice and my-tasks list; double header ("مهمة من المدير" prefix from
  delegation.telegram_prefix + "📌 مهمة جديدة"); technical "وقت الإرسال/التحديث" line; typo "كت مهمة" in routes_tasks.py
  reassign notice; "▶️ بدأت" button still shown after start; after "تم" the same message is edited twice.
- 2026-11-03: owner saw the new Telegram look (dist/telegram_new_look.png, commit 28a345f, not shipped, no "تمام" yet).
  New request: a FOLLOW-UP GROUP on Telegram that sees everything the manager/employee sees (esp. "تم", so nobody
  reminds a finished task), members can remind but not change status. Started in `app/followup.py` (WIP, not wired).
  Owner ended the session here — everything to do next is in `docs/handoff/SESSION_9.md`.

## Session 9 (2026-11-03)
- Branch `claude/zealous-lamport-x69beu` = `claude/modest-faraday-syi9e5` + the follow-up group. Server still 6a5955a.
- Follow-up group DONE on the branch (`app/followup.py`, tests/test_followup.py, settings box at the top of
  /telegram-groups, `/api/followup`). One scan per 30 s in the LAN worker over tasks, task_events, task_comments
  (page comments only; Telegram comments are the note/caption), task_attachments (file itself sent) and notifications
  (reminder kinds only), cursor `followup.cursor`. Group card per task: outbox types `followup_card`/`followup_edit`/
  `followup_file`, rendered at send time, message ids in table `followup_messages`, edited on every status/edit/
  reassign/archive/restore/late. «ذكّر الموظف» only on the card and the late message (event messages: link only).
  New task_events: `restored` (restore_task). `edited` notes now carry `_old` values.
- Preview for the owner: dist/followup_group_preview.png (capture script idea in SESSION_9 "capture"; dist/ is gitignored).
- Owner: «عجبتني الصورة» (= تمام). 8080 (نواقص الموردين) works again. 18:00 supervisor summary: he does not know yet.
  He asked to choose in the settings who may act: added `remind_ids` (only those employees, matched by Telegram user id
  = employees.telegram_chat_id, may press «ذكّر»; empty = everyone in the group). Group MEMBERSHIP itself is managed in
  Telegram (bots cannot list or add members).
- Package `followup_group` built: commit bcc6ed2, BASE 6a5955a, branch `claude/zealous-lamport-x69beu`, 10 files
  (6d1a6a0 port-only installer + 28a345f Telegram texts + follow-up group). NOT confirmed installed, NOT merged.
- Owner installed `followup_group` and linked a group (he saw the morning list there; no status report yet).
  Feedback: all tasks came in ONE message, nobody can act on one task. Package `followup_tasks` (commit e98e2a8, BASE
  bcc6ed2, 4 files) given — NOT confirmed: morning list = header + one message per employee with a button per task
  (`fu:open:ID` posts the card now); Reply to any group message about a task = comment on it (table `followup_refs`,
  saved as task_comments user_id NULL + event 'comment' source telegram_group, sent to the employee; only `remind_ids`
  people if set); button «📋 أرسل قائمة المهام الآن» (POST /api/followup/digest-now). After install: status report,
  then merge into `main` (server = e98e2a8).
- Report 06:35 (2026-11-04): `followup_tasks` installed 06:35; 8797 lan+workers, 8798 external, 8799 test all on
  e98e2a8. `main` fast-forwarded to the branch. Sync incremental OK (seconds, unchanged=946). Off-site 02:00 backup OK.
  `?secret=` refused: none. Duplicates: none. Test copy data still from 2026-10-31 (TEST_COPY_CREATE.cmd never re-run).
  Still ask: does the per-task morning list / Reply-comment work in the real group? 18:00 supervisor summary arrived?
- 2026-11-04: owner asked for livelier, clearer group messages. Group texts are now Telegram HTML (bold, emojis, ━ separators,
  status/priority icons; `followup.h()` escapes user text, `send_html` falls back to plain if Telegram refuses the HTML;
  file captions stay plain). Preview dist/followup_lively_preview.png. Package `followup_lively` (commit d4d84ab, BASE
  e98e2a8, 3 files) given — NOT confirmed. Font size cannot be changed on Telegram (only bold/italic).
- 2026-11-04: owner: dashboard looks "like a kids' app", wants a professional one that uses the space. Redesigned `/`
  (command_center.html + scoped `#dx` block at the end of bim-ds.css; /api/v2/dashboard gained due_today, unassigned,
  unseen, done_week, mix, trend, team done7). Every old action kept (quick add/Ctrl K, period, mark done, team filter,
  profile links, activity); the separate "quick filter by employee" card became an employee select + clickable team rows.
  Before/after: dist/dashboard_old.png / dashboard_new.png (demo data). Package `dashboard_pro` (commit e4f1485, BASE
  d4d84ab = followup_lively, so lively must be installed first) given — NOT confirmed.
- 2026-11-04: owner wanted fewer reminder options covering everything ("every 10 days"). Agreed 3 options: مرة واحدة /
  يتكرر (every N ساعة|يوم|أسبوع|شهر from a start time; hours only in working time) / قبل الموعد (30 min..2 days).
  `app/reminders.py` + `bim-reminder.js` (new-task window, 🔔 window in the quick list and on the task page). On first start
  `reminders.migrate()` rebuilds task_reminders (old CHECK removed, every_n/every_unit/before_minutes added, old rows
  converted, last_sent_at -> local time). Rolling back to old code keeps working but old code ignores the new types.
  Package `reminders3` (commit 7da6b1d, BASE e4f1485 = dashboard_pro) given — NOT confirmed. Install order:
  followup_lively -> dashboard_pro -> reminders3.
- Session 9 ended 2026-11-04 at the owner's request. Next: `docs/handoff/SESSION_10.md` (3 packages waiting for install,
  in order followup_lively -> dashboard_pro -> reminders3; then status report and fast-forward `main`).

## Session 10 (2026-11-04)
- Owner says `followup_lively`, `dashboard_pro`, `reminders3` are installed (NO status report yet -> `main` not moved).
- Owner asked how to remind an employee again by WhatsApp/Telegram. Before: Telegram «🔔 تذكير» only on /my-team and the
  employee profile, the follow-up group button, scheduled reminders; WhatsApp only through «توزيع المهمة» (logged as a
  delegation). Package `remind_now` (commit 5adabad, BASE 7da6b1d, 5 files) given — NOT confirmed: task page buttons
  «🔔 ذكّر الآن (تلغرام)» / «💬 ذكّر على الواتس», POST /api/tasks/{tid}/remind (tasks.edit + team scope, Telegram
  at most once a minute per task, WhatsApp = wa.me link, the manager presses send), task_event `reminded` + audit
  `task_remind`, follow-up group shows it (kind `reminders`). After the report shows 5adabad on all ports: fast-forward `main`.
- Report 20:29 (2026-11-10): all 19 packages done; 8797 lan+workers and 8798 external on 5adabad (`remind_now`); 8799 test
  copy not running (data still 2026-10-31). `main` fast-forwarded to df21ef6 (= 5adabad + docs). Sync incremental OK,
  off-site 02:00 OK (one failure 11-06), `?secret=` refused: none, duplicates: none.
  FOUND: the follow-up group was upgraded to a SUPERGROUP; its chat id changed and every group message since 2026-11-10
  06:00 failed (119 failed rows, 400 + migrate_to_chat_id). Those failed rows are NOT retried (stale).
- Owner: «ذكّر» said «غير مربوط» for an employee shown as «✅ مربوط» — cause confirmed by him: «إرسال Telegram» was off.
- Package `telegram_fixes` (commit 052c218, BASE 5adabad, 8 files) given — NOT confirmed: `main.telegram_block_reason()`
  names the real cause (not linked / sending off / channel web-only / notice kind off) on both reminder routes; list and
  profile show «مربوط · الإرسال موقوف»; finishing a Telegram link turns sending on; `telegram_service._api` follows
  `migrate_to_chat_id` (moves telegram_groups + pending outbox, audit `telegram_group_migrated`, resends once, not edits);
  webhook handles the migrate service message too.
- Owner unhappy with the dashboard again ("kids' game") and says there are too many pages (admin menu = 30 entries).
  Advice given: do NOT redesign blindly (8th look change); first a short menu (6 daily pages + «⚙️ الإعدادات» page
  holding the rest, nothing deleted; employee sees مهامي only), then the dashboard from a screenshot + 3 concrete
  complaints, approved as a picture before code. Waiting for his answer.
- Owner: «سوّيه انت» (no screenshot, no list). Dashboard v3 "sober" committed (38a607d, NOT shipped): see commit message.
  Finding: the "kids' game" feel comes mostly from the SHELL (3D Fluent icons in the rail and top bar, peach active item,
  beige top bar), which he himself asked for on 2026-10-31/11-01. Shown 3 pictures: current / A = v3 only /
  B = v3 + plain line icons (shell_nav.ICONS paths already exist) + white rail, dark active item (B was a scratch-copy
  preview of base.html only, not committed). Waiting for A or B. Package must use BASE 052c218 (telegram_fixes) once
  that one is confirmed installed.
- Owner chose A and says `telegram_fixes` is installed (no status report yet -> `main` stays df21ef6 = 5adabad).
  Package `dashboard_v3` (commit 0b7aca0, BASE 052c218, 2 files: bim-ds.css + command_center.html) given — NOT
  confirmed. After the report shows 0b7aca0 on 8797/8798: fast-forward `main` to the branch.
- Report 20:45 (2026-11-10): `telegram_fixes` 20:38 and `dashboard_v3` 20:44 installed; 8797 lan+workers and 8798
  external on 0b7aca0. `main` fast-forwarded to the branch. Follow-up group migration not yet proven (no group send
  since the install; 8 rows "retrying" may be old-chat rows that will migrate on their next try) — next report: no new
  "upgraded to a supergroup" failures. Sync: 20:32 Google-side error + 20:37 timeout, 20:42 OK (transient). Minor:
  scheduled.log shows "WARN: ERROR: 'charmap' codec can't encode" (Arabic error text printed on cp1252) — cosmetic, not fixed.
- 2026-11-10: follow-up group works again (owner: the task list arrived). Owner: dashboard v3 barely changed (as warned),
  still too many pages. Short menu built: `shell_nav.PRIMARY` (/, /my-work, /my-team, /tasks, /recurring, /employees,
  /team-performance) + «الإعدادات» = /settings (`settings_hub.html`, `shell_nav.hub`), all other pages as tiles there.
  Package `short_menu` (commit 124a711, BASE 0b7aca0, 4 files) given — NOT confirmed. Option B (plain line icons) still on the table if he
  asks for a less playful look; preview recipe: inline <svg><path d="{{ l.icon }}"> instead of the 3D <img> in base.html.

## Session 10, 2026-11-23: owner asks for a full review (employees + the follow-up person say "not smooth")
- Facts found in code: /my-work polls /api/tasks every 3 s and that returns ALL non-archived tasks incl. every done one;
  /task/{id} reloads every 3 s and redraws buttons/participant selects/comments unconditionally (lost clicks, flicker);
  every page also pings health twice (bim-ui-v510 12 s + bim-shell 15 s) and the bell (60 s) = ~30 req/min per open tab.
  base.html loads 9 scripts on every page, 3 blocking (record-management.js is for one page only); bim-ds.css 90 KB of
  stacked layers. Overlapping pages: reports (team-performance/operations-reports/workload/telegram-dashboard), logs
  (activity-log/audit/record-management), access (users/access-control/permissions/page-visibility/security), 4 task views.
- Usage data exists: user_activity kind='page'. check_status.py now prints "[pages opened, last 30 days]" (views/people by
  role, never-opened list) and "[where employees act]" (status changes by source). /settings added to activity_log.PAGES
  (was not logged). Given as dist/BIM_Check_Status.zip (extract, run CHECK_STATUS.cmd as admin); also ships with the
  next package. Proposed order: 1) speed package (polling 30 s, redraw only on change, my-work = open + done last 7 days,
  one health ping, page-only scripts) 2) delete/merge pages from the usage numbers 3) 3 concrete complaints each from
  2 employees + the follow-up person, then rework /my-work and /my-team. Waiting for his go.
- Report 13:38 (2026-11-23): `short_menu` installed 11/10 20:55; 8797 lan+workers on 124a711. 8798 EXTERNAL DOWN: task
  "BIM Tasks External 8798" Ready, Last Result 267014 (= terminated), last start 11/18 15:55 (both tasks restarted then,
  probably a reboot); no 8798 process. If the tunnel points to 8798, task.bimdamascus.com and maybe the Telegram webhook
  are down (tunnel config is not in the repo; the example points to 8797 — ask). Owner told to run START_BIM_NOW.cmd.
  130 failed Telegram rows = 11/15 12:30-13:00 no internet/DNS (getaddrinfo) + the old 11/10 supergroup rows.
- USAGE (30 days): only 2 admins + 3 deputies open the website; supervisors and employees: 0 page views. Employees act on
  Telegram (status changes: telegram 44, dashboard 1). So employee complaints are about the TELEGRAM flow, not /my-work
  (the /my-work 3 s polling hurts nobody). Top pages: /tasks 293, / 186, /task 91, /employee 76, /my-team 76, /employees 72,
  /archive 56, /recurring 50. Never opened: /telegram-health, /telegram-dashboard, /page-visibility, /my-work
  (/settings not logged before 07574ec). Low (<=10): workload, operations-reports, audit, notification-center,
  automation-center, integrations, handover, job-profiles, iphone-setup, system-health, sync, backup, permissions.
- 2026-11-23: owner: "works from outside via the domain" -> tunnel most likely points to 8797 (main.gateway_of treats
  Cloudflare headers as external, so external rules still apply). 8798 is then unused; confirm in the next report and
  consider removing it. Owner approved: cleanup + calmer task page + a RADICAL new dashboard keeping every option.
- Package `home_v4` (commit f77dc69, BASE 124a711, 12 files + 3 deleted templates) given — NOT confirmed:
  feba1e0 (removed /telegram-health, /telegram-dashboard, /page-visibility + their page-only APIs and the page-hiding
  feature; «عبء العمل» is a tab of «التقارير»; /task/{id} and /my-work refresh every 30 s and redraw only on change),
  07574ec (status report page usage), f77dc69 (new home: `#bd` block in bim-ds.css, old `#dx` deleted; written
  briefing instead of tiles, one queue with 3 collapsible sections, team/mix/chart/activity on the side). Screens:
  scratchpad v4_desk.png / v4_phone.png (demo data). Shell 3D icons untouched (owner chose A on 11-10).
- 2026-11-23: owner installed `home_v4`, first saw the new home UNSTYLED, then after a refresh: «تحدث، تمام».
  ROOT CAUSE: main._asset_version globbed '*.[cj]s' (= .js only), so CSS-only updates (dashboard_v3, home_v4) kept the
  same ?v= and browsers kept the cached old bim-ds.css. Fixed in 2536fd1 (css+js hashed, tests/test_asset_version.py),
  NOT shipped yet: goes with the next package. Owner also asked for EVERYTHING new from the login page to every page.
- 2026-11-23: owner shared the separate alert bot (Sheets + Apps Script + Cloudflare, ~50 groups, «تنبيه» reply ->
  P-xxxxx issue). Decided: rebuild in OUR bot, start fresh (no import). `app/alerts.py` + hook in the webhook's group
  branch: allowed = linked employee in followup remind_ids, or (list empty) admin/deputy/supervisor account; task
  source `telegram_alert`, code ALERT-n, shown as «ت-n»; table telegram_alerts (UNIQUE chat_id+message_id). Not done
  (deliberately): storing all group messages, members/memberships, a separate «إعادة فتح» button, importing old P-alerts.
  Needs on Telegram: bot in every group + privacy mode OFF in BotFather (/setprivacy -> Disable), then re-add the bot.
  Package `group_alerts` (BASE f77dc69 = home_v4, includes 2536fd1 css cache fix) given — NOT confirmed.
- 2026-11-23: owner asked "where are the alerts" -> wants ONE page for everything about them with the old options, and
  again EVERY page new (threatened to leave for ChatGPT). Built (3e59d83): /alerts page + APIs (alerts.page_data,
  set_status incl. reopen, reason), alert private card = old buttons (alert:ID:work|wait|done|reopen + note=reason),
  menu item «التنبيهات»; IDENTITY v5 = last layer in bim-ds.css (`html body.ds ...`; `:not(#_)` used where the old tiles
  rules with long button:not() chains would win), base.html/settings_hub/profile use line icons (shell_nav.ICONS) instead
  of icons3d. Package `new_identity` (BASE 818e6d6 = group_alerts) given with screenshots — NOT confirmed. If the
  installer refuses (group_alerts not installed), rebuild with BASE f77dc69.
- 2026-11-23: owner: v5 still "only colours"; wants SEVERAL styles to choose from. Mock-ups (static HTML, demo data) in
  docs/design/styles_2026-11-23/: s1 = top menu + 3 board columns (متأخرة/اليوم/منجزة) + team column, blue; s2 = dark
  "control room", dark sidebar, KPI row, dense table; s3 = people first: big employee cards with their tasks, greeting
  sentence, pill top menu, floating add button, green; s4 = inbox: dark icon rail, task list pane + task detail pane with
  actions/timeline/comments, warm orange. Waiting for his pick; then rebuild the shell + main pages in that layout.
- 2026-11-23 (cont.): owner wants pages "like Excel": clear bold font, clear columns. Excel mock-ups added
  (docs/design/styles_2026-11-23/x1..x3): x1 = classic sheet (green bar, gridlines, row numbers + A..I letters, filters,
  summary cells, SHEET TABS at the bottom for المهام/التنبيهات/الموظفون/...); x2 = green header, rows GROUPED by employee
  with subtotal rows, side menu; x3 = navy header, KPI as bordered cells, big table + "ملخص حسب الموظف" pivot. Cairo/Plex
  600-800, 17px, conditional colours on status cells. Waiting for his pick.
- 2026-11-23: owner: "we stopped opening the site because we hate it" (so low usage = aversion, not lack of need).
  His three complaints: «بضيع وما بلاقي وين الشي», «بدي كبسات كتير», «الشاشة مليانة». Root cause admitted: every
  redesign restyled the ~40 old pages; their structure stayed. New direction: small NEW screens beside the old ones,
  tried in use. Step 1 built: «المتابعة» /follow (follow.html + #fw block in bim-ds.css; existing APIs only): search,
  5 filters, team chips, list + detail with one-click status/remind/move/comment, alerts' own steps, quick add.
  Next screens (only after he uses this one): new task, team, alerts, settings.
- Installer now supports `also_base` (build_update.py --also-base): package `follow_screen` (commit 12d86ab, BASE
  f77dc69, also 818e6d6 / 3e59d83, cumulative: group_alerts + new_identity + follow) given — NOT confirmed.
- 2026-11-23: owner: "build it new from scratch, 100% different, professional; you have the whole system". Built
  INTERFACE v2 (d2e0ff3): `app/routes_v2.py` (NAV list, `_page`), `templates/v2/{base,home,tasks,alerts,team,recurring,
  reports,settings}.html`, `static/v2.css` + `static/v2.js` (window.V helpers). Own top-nav frame, no bim-ds.css. Existing
  APIs only. Login page rebuilt on v2.css; `_open_session` sends managers + supervisors to /v2 (employees /my-work).
  Old interface reachable from /v2/settings («الواجهة القديمة كاملة» = /). Rare admin pages still old.
  Package `new_interface` (BASE f77dc69, also 818e6d6/3e59d83/12d86ab, cumulative) given — NOT confirmed.
  Next (after his feedback): rebuild the rare pages he still opens inside v2, then retire the old shell.
- 2026-11-23: owner wants Chrome's «install» button. Manifest icons were the 355x408 logo declared as 192/512 (Chrome
  refuses) and v2 pages had no manifest link / service-worker registration. Added square app/static/icon-192.png and
  icon-512.png, new manifest (name «بيم دمشق - المهام», start_url /v2, standalone), v2/base.html links it and registers
  /service-worker.js; /v2 sends employees to /my-work. CDP Page.getInstallabilityErrors on localhost: none.
  Works only over HTTPS (task.bimdamascus.com) or localhost, NOT on http://<LAN-IP>:8797 (browser rule).
- 2026-11-24/25: owner asked how «تنبيه» works -> explained setup (privacy off or bot ADMIN in each group, reporters
  must be linked + in remind_ids, stop the old Apps Script bot). His bot was created on another phone number: advised to
  make the bot a group admin instead of a new bot (no token in chat; a token-change tool only if he insists).
  Session 10 ended here. Next: `docs/handoff/SESSION_11.md`.

## Session 11 (2026-11-25) — details in docs/handoff/SESSION_12.md
- Branch `claude/lucid-rubin-mwn175` (= session-10 branch + this session), draft PR bimdamascus-wq/bim-tasks#1. No status
  report this session; `main` still 124a711. Last package `full_25nov` (d225f22, cumulative, BASE 4536fd0).
- «تنبيه» (app/alerts.py): silent refusals caused confusion -> the bot now says why; any linked active employee may
  log an alert; others' alerts: alerts.is_manager. Owner's old Apps Script system used REPORTER_IDS (read, not in repo).
- tools/change_bot: switch the Telegram bot from the server (ASCII-only .cmd; Arabic in .cmd closed the window).
- Look: SHEET v6 = last block of bim-ds.css (owner picked option 2 «جدول بخطوط» for every page). Columns resizable by
  dragging header edges (static/bim-colresize.js, localStorage). Keep the 2026-11-02 rule: default widths fit content.
- Employee page archive button + new task preselects the employee; task page edit dialog + back-to-employee; new-task
  window stays open, remembers the last employee, and can add several titles in one save.

## Session 12 (2026-11-26)
- Owner asked for an automatic monitor (check every minute, log down/up times). Did not exist (only /health and the
  manual status report). Added `tools/uptime_watch/` (zip dist/BIM_Uptime_Watch.zip, standalone, no app change):
  task `\BIM Tasks\Uptime Watch` (SYSTEM, every minute) hits 127.0.0.1:8797/health (2 tries), writes
  logs\uptime.log only on change: DOWN + clues (port listening, LAN task status, memory, disk, internet, last err.log
  lines), UP + minutes down, GAP when the watcher itself did not run (reboot; shows Windows boot time). Read only:
  never restarts anything. Status report shows the last 30 lines. Not run on Windows here — ask for the first report.
- Owner asked to REMOVE the login lockout after repeated wrong passwords and the Telegram login code (both annoyed him).
  Done in 2be6883: routes_auth.login has no lockout and no MFA branch (attempts still logged in login_attempts);
  /account MFA panel hidden (mfa_available False), /security MFA section + checklist item removed, LOGIN_* constants
  gone. /login/verify and the MFA tables stay (dead, harmless). iPhone wrong-key limit (10/15 min per IP) kept.
  Risk told to the owner: the domain is on the internet, so only the password protects accounts now.
  Package `no_lock` (2be6883, BASE 4536fd0, also_base ... d225f22, cumulative over full_25nov, 16 files) — NOT confirmed.
- 2026-11-26: owner asked for a full PDF manual (every page/button, for a new employee or a new manager). Built
  dist/BIM_Tasks_Manual.pdf (37 pages, 14 chapters, real screenshots of a demo copy); sources + rebuild steps in
  docs/manual/. Subtitles of /security and /account no longer mention the login code (e7b3181); `no_lock` rebuilt
  to include it (08f294d) and re-sent. Update the manual (docs/manual/build.py) when pages change.
- 2026-11-26 13:39: owner installed the uptime watch (first lines: WATCH STARTED, UP 8797 answers). Works on Windows.
  Launchers rebuilt (8e6a0d4): check files before elevating + pause on refused UAC (the window had vanished).
  `no_lock` (8e6a0d4) re-sent — NOT confirmed installed.
- Report 13:48 (2026-11-26): `no_lock` installed 12:54 (first build 2be6883); 8797 lan+workers and 8798 external on
  2be6883. `main` fast-forwarded to 2be6883 (later commits e7b3181 subtitles + 8e6a0d4 launchers not on the server yet).
  Uptime watch Ready/0. Sync incremental OK. NEW: since 2026-11-26 ~02:00 Telegram «chat not found» for many people
  (off-site backup to admin ابومحمدكريم, task cards to آية نسب / نور قاوقجي / سدرة محايري) + «message to edit not found»:
  matches a BOT CHANGE (users never pressed Start on the new bot; old bot's messages cannot be edited). Off-site backup
  last OK 2026-11-25 02:00. Asked the owner to confirm and to have each person press Start on the new bot.

## Session 13 (2026-11-29) — details in docs/handoff/SESSION_13.md and docs/audit/AUDIT_2026-11-29.md
- Owner asked for a Microsoft Fluent 2 modernization; told to decide himself -> kept «جدول بخطوط» on Fluent 2 rules.
- DESIGN RULE: `app/static/bim-ds.css` is ONE design system (tokens in :root, components, page blocks, home, small
  screens). The old override layers are gone. Change tokens/components; never append an override layer again.
  Base element rules use `:where()` so a component class wins without !important.
- ONE home at `/` (command_center.html, /api/v2/dashboard with viewer scope + open alerts) for admin, deputy and
  supervisor; employees -> /my-work. `/v2` interface retired (routes_v2.py = redirects only). Login lands on `/`.
  PAGE_PERMS '/' = tasks.edit. Menu = shell_nav.SECTIONS (home / tasks / team) + الإعدادات.
- Tables with `data-plain` get no column filter and no width grip.
- Package `fluent_step1` (commit c3c4020, BASE 2be6883, also 08f294d/8e6a0d4, cumulative) given with before/after pictures — NOT
  confirmed. Test copy must be refreshed first (data 10-31).
- 2026-11-29 (cont.): owner sent a sheet of 9 requests; all done in f9b09a8 (see commit message): password min 6,
  searchable selects (8+ options, bim-shell.js), quick-edit rows keep their place, hover full text, recurring «كل عدة
  أيام» + send days (table bim_recurring_every), alerts «آلية الحل» + «المسؤول». Package `fluent_9req` (commit
  f9b09a8, BASE 2be6883, also 08f294d/8e6a0d4) REPLACES `fluent_step1` (never installed) — NOT confirmed.
  Request 7 («يرجع بعد تم»): fixed tasks already do (test); if he meant a normal task with a «يتكرر» reminder, that
  stops at «تم» by design — ask which screen he used.
- Installer refused `fluent_9req`: the owner HAD installed `fluent_step1` (system on c3c4020; test copy or live not
  said). Rebuilt as `fluent_9req_b` (commit b642669 = f9b09a8 + docs, BASE 2be6883, also 08f294d/8e6a0d4/c3c4020).
  Next report: if 8797 shows c3c4020 or b642669, fluent_step1 is live -> fast-forward `main` accordingly.
- Owner clarified: «آلية الحل» and «المسؤول» belong in the BOT. Done in 19bd207: alert card buttons «🛠 آلية الحل»
  (pending text -> telegram_alerts.resolution) and «👤 المسؤول» (own name list alert_people with «🔎 بحث» and
  «➕ إضافة اسم»; default = message author; stored in telegram_alerts.assignee). /alerts shows both read-only (the
  employee picker from f9b09a8 removed). Package `fluent_9req_c` (commit 19bd207, BASE 2be6883, also 08f294d/8e6a0d4/
  c3c4020/b642669) supersedes _b — NOT confirmed. Old alert cards keep their old buttons; new alerts get the new ones.

## 2026-12-01: owner edited/merged program files on the server by hand ("خربطة")
- Server not reachable from here (no attached folder). Given dist/BIM_Repair.zip (tools/repair_code, commit dc952b6):
  CHECK_FILES.cmd = read-only diff vs known-good files -> desktop BIM_Repair_Report.txt; REPAIR_FILES.cmd = backup to
  _safe_patch_backups/repair_<time>, restore known-good files, restart 8797/8798 only, auto-undo if /health fails.
  data/ and .env never touched. After a repair app/release.json = dc952b6 (same app code as 19bd207):
  the next package needs --also-base dc952b6. Waiting for the check report.
- Report 11:21 (2026-12-01): owner MOVED the system: C:\BIM_Tasks_Server -> C:\BIM_Tasks\Server, test copy ->
  C:\BIM_Tasks\Test, and edited the 24 files that hold the old paths (the only changed files; nothing missing/extra).
  8797 lan+workers and 8798 external answer on 19bd207. Task \BIM Tasks\LAN NOT found; external task runs
  C:\BIM_Tasks\Server\RUN_EXTERNAL.cmd. REPAIR withdrawn (it would restore old paths). Given BIM_Repair.zip v2 (check
  only, shows the changed lines + all BIM tasks). NEXT: mirror his new paths in the repo (backups dir?), make installers
  and tools find the root instead of hard-coding C:\BIM_Tasks_Server, recreate the LAN task if missing.
- Report 11:24 (2026-12-01): his path edits = C:\BIM_Tasks_Server -> C:\BIM_Tasks\Server, ..._Test -> C:\BIM_Tasks\Test,
  backups -> C:\BIM_Tasks\Backups. All tasks point to the new folder (External, Backup Hourly/Daily Full, Sheets sync,
  Uptime Watch) EXCEPT \BIM Tasks\LAN = missing (RUN_LAN.cmd running by hand). acb8c5d: repo follows the new paths
  (+ STOP_LAN.cmd he missed). BIM_Repair.zip v3 (acb8c5d): CREATE_LAN_TASK.cmd + CHECK_FILES.cmd. Expected recheck:
  only STOP_LAN.cmd and tools/make_test_copy.py differ (both fixed by the next package). Next package BASE = 19bd207.
- 2026-12-01: owner ran CREATE_LAN_TASK.cmd -> «انعملت مهمة LAN» (\BIM Tasks\LAN -> C:\BIM_Tasks\Server\RUN_LAN.cmd, same
  trigger/account as the external task). Server = 19bd207 on 8797/8798 in C:\BIM_Tasks\Server. `fluent_9req_c` IS
  installed (release.json 19bd207) -> main can be fast-forwarded to 19bd207 once he confirms the look works.
  Next package: BASE 19bd207 (ships acb8c5d STOP_LAN.cmd + make_test_copy.py path fixes).
- 2026-12-01: owner showed a Telegram message in MOJIBAKE («â³ Ù‚Ø¨Ù„ Ù†Ù‡Ø§ÙŠØ©...» = «⏳ قبل نهاية الشيفت», workers.py:145).
  Cause: when he edited the paths, his editor opened UTF-8 files as ANSI and saved them, so Arabic in the 24 edited
  files (workers.py, routes_backup.py, telegram_media.py, sync_all.py, ps1 tools ...) is garbage. Package `fix_arabic`
  (commit 7fd54cb, BASE 19bd207, 32 files) = the repo versions with his NEW paths and correct UTF-8 — NOT confirmed.
  LESSON: never ask the owner to edit files by hand; give a tool.
- 2026-12-01: owner asked for edit + archive on /alerts and a less «formal, like a book» home; approved the picture
  («نفذ»). Package `home_alerts` (commit 91b4408, BASE 19bd207, also 7fd54cb; cumulative incl. fix_arabic) — NOT
  confirmed. Home = tinted icon tiles, task cards under tabs, people list, donut, timeline (#bd block in bim-ds.css).
- 2026-12-01: owner: «ماني عارف استخدم النظام، كل صفحة شكل، الأحرف صغيرة بدها مجهر» (screenshot of quick edit). Cause:
  manage.html inline <style> 10.5px !important. Fixed + type ramp +1px (0ca94ab). Package `readable` (commit 0ca94ab,
  BASE 19bd207, also 7fd54cb/91b4408; cumulative incl. fix_arabic + home_alerts) — NOT confirmed.
  OPEN (his real complaint): pages still have different structures. Proposed: one page pattern (title + actions bar +
  filter bar + one list/table) applied to the 6 most-used pages, shown as pictures first.
- Session 13 ended 2026-12-03. Next: docs/handoff/SESSION_14.md (package `readable` waiting; then one page structure).

## Session 14 (2026-12-03) — branch `claude/clever-euler-1t9t6h` (from claude/blissful-hypatia-k8x8yn)
- No status report yet; `readable` still not confirmed. `main` NOT moved.
- Owner: «طلبت فلترة تصاعدي وتنازلي بمراجعة المشتريات، بدي ياها بكل النظام». Purchases live in the OTHER system
  «الصندوق الموحد» (repo bimdamascus-wq/bim-unified, its handoff docs/NEXT-AR.md). Done there on branch
  `claude/clever-euler-1t9t6h` (from its claude/relaxed-johnson-zzaz04): 1.18.0 = click any column header to sort
  asc/desc in every table; package dist/BIM_Unified_v1.18.0.zip (+ UPDATE_1.18.0_AR.txt, install with UPDATE.bat).
  WITHDRAWN 09:12: the unified box's own conversation pushed its 1.18.0 (7146287, sort + Excel filters, superset) to
  claude/relaxed-johnson-zzaz04 at the same time; bim-unified#2 closed, owner told to install THAT package, not ours.
  Here, tables already had sort in the filter menu (bim-excel-filter-v2.js) but Arabic-rendered dates
  (bim-v81-center-ar.js) and «1,250»/Arabic digits sorted as words — fixed.
- Owner: a page listing all Telegram groups and their members. /telegram-members (tab next to /telegram-groups,
  employees.edit; app/tg_directory.py, tables tg_chats / tg_chat_members, webhook `observe`, button «تحديث من تلغرام»
  = getChat + getChatMemberCount + getChatAdministrators). Telegram has NO API to list all members: the page shows
  count vs known; people appear when they write/join/leave (bot must see group messages: admin or privacy off).
- Package `tg_members` (commit ed54bbd, BASE 19bd207, also 7fd54cb/91b4408/0ca94ab; cumulative incl. readable,
  48 files) — NOT confirmed.
- 2026-12-04: owner sent an English "FULL SYSTEM UI/UX REDESIGN — ENTERPRISE STANDARD" brief. Done as an enterprise pass
  on the ONE design system (no new layer, no new pages): page frame tokens `--page-max/--page-pad/--page-gap` in :root
  (all containers use them; small screens change only the tokens); tables with a long-text column get `.ds-fill`
  (bim-shell.js fitTables) and fill the card, other columns stay content-width; sticky headers inside table boxes on
  desktop; the 6 universal/record pages on page-shell + `.u-app` field grid (no inline styles left in universal.js,
  record-management.js); h1 without emoji. 41 pages + login shot at 1840 and 390 px: no horizontal scroll, no console
  errors (only /api/iphone/setup 500 = no iPhone secret on the demo, by design). Package `full_width` (commit 3f877c2,
  BASE 19bd207, also 7fd54cb/91b4408/0ca94ab/ed54bbd; cumulative incl. tg_members, 72 files) — NOT confirmed.
  Before/after picture: dist/full_width_before_after.png (gitignored).
- 2026-12-04 (cont.): owner sent a second English brief («COMPLETE SYSTEM UI/UX REINVENTION, CODE AUDIT»). Done:
  COMMAND BAR design — base.html has NO side menu any more: dark `.ds-bar` on top (brand, ds_nav links, search, bell,
  state, account/logout; id dsSide kept for the drawer <=1280px), white `.ds-context` strip (crumb + tabs + date), page
  titles on a white header band. Tokens: warm stone bg, petrol-navy `--brand`, ink `--bar*`, BIM red `--accent` (identity
  only, never for actions), `--th` table headers. Audit: /docs+/openapi off, task field validation (500 on bad priority),
  dead v510 code. Details + verification: docs/audit/AUDIT_2026-12-04.md. Checkpoint tag `pre-reinvention-2026-12-04`.
  Package `command_bar` (commit 09e1bfb, BASE 19bd207, also 7fd54cb/91b4408/0ca94ab/ed54bbd/3f877c2; cumulative incl.
  full_width + tg_members, 76 files) — NOT confirmed. Replaces `full_width` (never installed).
- 2026-12-04 (cont.): owner rejected `command_bar` as "only the outside changed" and demanded a STRUCTURAL rebuild of
  every page. Done: every page (except /login) re-composed with layout components in bim-ds.css (`.wb` rail+data,
  `.wb--insp` inspector, `.wb--rec`, `.wb--cfg` indexed settings sections, `.ph` header with facts, `.rlist` count
  filters, `.sheet`, `dl.kv`) + bim-shell.js helpers `bimFacts`/`bimRail`/`bimCount`/auto `nav.cnav[data-auto]`.
  All element ids kept (snapshot: only ids ADDED). Moved, not removed: /employees and /users row buttons now in the
  inspector of the selected row; workload task links per selected employee. Restored: Telegram queue (+ retry) in
  /automation-center (no page since home_v4); fixed dead /telegram-health links and the employee 403 ping.
  Matrix, unverified list, rollback: docs/audit/STRUCTURAL_2026-12-04.md. Before/after: dist/structural_before_after.pdf.
  Package `structural` (commit 89b8856, BASE 19bd207, also 7fd54cb/91b4408/0ca94ab/ed54bbd/3f877c2/09e1bfb; cumulative
  incl. command_bar, 90 files) — NOT confirmed. Session ended -> docs/handoff/SESSION_15.md.
- Report 21:17 (2026-12-04): `full_width` 18:51, `command_bar` 19:39, `structural` 21:11 installed; 8797 lan+workers and
  8798 external on 89b8856. `main` fast-forwarded to 89b8856. Owner: "home did not change" — true, the home only got a
  rearrangement (same pieces); offered 3 pictures of a truly new home, waiting. Desktop report shortcut still missing
  after install (cause unknown; read logs\update_structural_*.log if he sends it).
  OPEN: off-site backup FAILING since 2026-11-25 ("chat not found" for admin ابومحمدكريم = he never pressed Start on the
  NEW bot); hourly security_alert to him fails too (526 failed queue rows). Fix is on his phone: open the new bot, Start.
  Usage now: deputies use the site a lot (/tasks 226, /employees 134); never opened: /my-work, /operations-reports, /backup.
- 2026-12-04 late: owner angry: «كله فايت ببعضه» + «نسخة الآن» shows then something covers it. CAUSE (reproduced with
  his data volume): flex boxes inside the sticky, height-limited side column shrank, so their content spilled over the
  next box. Fix 98aa66d: `:is(.wb-rail,.wb-main,.wb-insp)>*{flex-shrink:0}`, side column no longer sticky, «نسخة الآن»
  in the /security header. Package `overlap_fix` (BASE 89b8856, 2 files) — NOT confirmed. Check after install:
  scratchpad squeeze idea = for every column child, scrollHeight > clientHeight without overflow:auto => squeezed.
  Offered: a package that brings back the pre-structural layout if he still wants it.

- 2026-12-04 night (session 15): owner sent a THIRD English brief («ENTERPRISE COMMAND CENTER») + a reference picture
  (ERP Pro dashboard: navy side menu on the right, white top bar, 5 tinted KPI cards, donut | line chart | alerts,
  bar charts, tasks, recent-operations table with tabs). Built (not shipped): shell = navy side menu (`.ds-side`, groups,
  report card, collapses to icons via #dsMenu, `bimNavMini` in localStorage; drawer below 1100px) + white top bar
  (date, round search, state, bell, account); tokens = blue `--brand` #1D5FD6, cool grey bg, radii 8/12; page heads on
  the background, `.ph-facts` as small tinted cards; home (`#bd`) re-laid as the reference: tinted KPI cards, donut,
  smooth 14-day lines, alerts, team, «المفتوحة لكل موظف» bars, «بنظرة سريعة», feed, work queue with tabs/table head.
  Checks: pytest 78, snapshot ids only added, cmp boss/samer/ahmad clean (only the renamed menu button and the logo
  link now inside the side menu), squeeze/overlap/HSCROLL clean on 40 pages at 1840/1280/390, contrast clean.
  Pictures sent; waiting for «تمام» before building the package (BASE = what the next status report shows).
  Demo here needs fastapi/httpx/h11/httpcore/annotated-doc cloned from GitHub on PYTHONPATH + an argon2 stub (no pip).
- 2026-12-05 (session 15 cont.): owner sent a FOURTH brief («DARNA MALL — NEXT GENERATION SAAS WORKSPACE»; the name
  is from another project, kept the BIM identity) + a reference VIDEO (app «Invelo»: grey page, floating dark pill dock
  in the top centre, orange active pill/actions, bento home, approval cards, calendar, dark invoice master-detail).
  Replaced the 12-04 navy side menu (never shipped) by the DOCK: base.html `.ds-top` = logo | `nav.ds-dock#dsSide`
  (icons, active = orange pill with label, title tooltips, scrolls sideways when narrow, own row <=1180px) | search,
  state, bell, account, logout. dsMenu/dsShade removed (no drawer). Tokens: grey #EDEDEF bg, `--brand` #C2410C orange,
  near-black `--bar`, radii 9/14. Home = bento: chart (done solid orange / added dashed) | «صحة الشغل» on-time ring +
  facts | donut; 5 coloured action tiles with «تابعها ←» pills; queue | alerts, team bars, feed. Vertical load chart dropped.
  BUG FIXED (live since `structural`): bim-shell.js was deferred, but page scripts call bimFacts/bimRail/bimCount from
  fetch callbacks that can run first -> "bimRail is not defined" (seen on /archive, /integrations); now not deferred.
  Other pages only inherit the shell/tokens: their inner layout is unchanged (told the owner; page-by-page next).
- 2026-12-05 08:10: owner: «BOLD TYPOGRAPHY EVERYWHERE» (no thin/regular text; Plex Arabic if his screenshot's font is
  unknown — no screenshot came). Done: IBM Plex Sans Arabic BOLD is the only face (one @font-face per script with
  `font-weight:100 900`, 400/500/600 files deleted), tokens `--fw:700` / `--fw-strong:800` (h1, KPI numbers; Plex has
  no 800, renders with Bold), every `font-weight:400|500|600` -> var(--fw), form controls/code inherit, fullwidth «＋»
  -> «+». Verified in Chrome via CDP getPlatformFontsForNode on 41 pages: only IBMPlexSansArabic-Bold (+ emoji).
- 2026-12-05 08:20 «كمل» -> page 1 of the page-by-page rebuild: /tasks (cards view) = «مكتب المهام» from the video's
  invoices page: `.tk` block in bim-ds.css; summary strip (open + status bar, late, due in 7 days, done) in #tFacts;
  dark desk: status chips (#statusList), people chips (#peopleList), search #q, «تصفية متقدمة» popover (all old filter
  ids kept), grouped list (#cards, rows select, «فتح» link per row keeps one-click /task/N) + #tkDetail card (steps,
  details, quick status via PATCH /api/tasks/{id}/status, Telegram remind, «فتح المهمة كاملة»). Alert tasks and
  accounts without tasks.edit get no quick actions. Browser-tested: status change, remind, filters, new-task window.
  Next pages in order: /alerts (cards with actions), /employees, /recurring, reports, settings.
- 2026-12-05 08:36 «اكمل كل النظام»: (1) RAIL -> CONTROL BAR for every page with `.wb-rail` (14 pages: activity-log,
  archive, operations-reports, alerts, audit, employees, job-profiles, my-team, permissions, recurring, settings,
  tasks?view=table, telegram-members, users): the rail is now one dark bar across the top of the work area (rbox =
  inline group, rlist = chips, fields inline), `.wb` has no rail column, so tables get the full width; `.wb--insp`
  inspector sticky beside the main area. (2) /alerts = approval CARDS (`.al-cards`, old table + its CSS removed; same
  actions). (3) /task/{id}: progress track (`.td-track` + `.tk-steps`). (4) dock lights «المهام»/«الموظفين» on
  /task/N and /employee/N (shell_nav.RECORD_OF). Pages without a rail (cfg/security/company/backup/sync/...) only
  inherit shell, tokens, bold type and the new head — not rebuilt individually (told the owner).
  Package `workspace` (BASE 89b8856, also 98aa66d) = everything of session 15 — NOT confirmed.
