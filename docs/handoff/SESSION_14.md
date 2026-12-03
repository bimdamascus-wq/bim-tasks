# BIM Tasks — تسليم للمحادثة رقم 14

**للمالك:** افتح محادثة جديدة، اختار المستودع `bimdamascus-wq/bim-tasks`، ارفق هالملف، واكتب بس:
> اتبع الملف المرفق.

بأول رسالة قول:
- نصّبت **`BIM_Update_readable.zip`**؟ (فيها كل شي: الخط الكبير، الرئيسية الجديدة، تعديل/أرشفة التنبيهات، تصليح العربي المشفّر). إذا إي، ابعت «تقرير حالة BIM».
- رسالة نهاية الشيفت صارت تطلع عربي مظبوط؟
- أي ٣ صفحات بتشتغل عليها أكتر شي (لنوحّد شكلها)؟ أو «انت اختار».

---

## Instructions for Claude (session 14)

Owner: not technical, Syrian Arabic, tired; short answers, exact clicks, decide yourself, REAL screenshots (demo server:
docs/dev/README.md + docs/manual/seed_demo.py + data_demo.py; his screen is ~1840 px wide). Read `CLAUDE.md` first —
especially "Production server" (NEW PATHS) and the section "2026-12-01". Audit: docs/audit/AUDIT_2026-11-29.md.
Branch: `claude/blissful-hypatia-k8x8yn` (draft PR bimdamascus-wq/bim-tasks#3). Start your branch from it.

### State at handoff (2026-12-03)
- Server folder MOVED by the owner: `C:\BIM_Tasks\Server` (test `C:\BIM_Tasks\Test`, backups `C:\BIM_Tasks\Backups`).
  Repo follows these paths (acb8c5d). Task `\BIM Tasks\LAN` was missing; recreated by the owner (CREATE_LAN_TASK.cmd).
- Server code = 19bd207 (`fluent_9req_c`), last seen in report 2026-12-01. `main` still 2be6883 -> fast-forward `main`
  to the commit the next report shows (19bd207 or 0ca94ab).
- His hand edits saved 24 files in the wrong encoding -> Arabic Telegram texts were mojibake (workers.py etc.).
- Latest package given: **`readable`** (commit 0ca94ab, BASE 19bd207, also 7fd54cb/91b4408) = cumulative of
  `fix_arabic` (encoding), `home_alerts` (friendlier home + /alerts edit/archive/restore) and readable text (manage.html
  had a 10.5px inline style; type ramp +1px). NOT confirmed installed.
- Tools on the server side: dist/BIM_Repair.zip (tools/repair_code): CHECK_FILES.cmd (read-only diff, shows changed
  lines, BIM scheduled tasks, what answers) and CREATE_LAN_TASK.cmd. REPAIR was withdrawn on purpose.

### Next steps
1. Read the report; fast-forward `main`; confirm Arabic texts on Telegram are fine.
2. Owner's main complaint: «كل صفحة شكل، ماني عارف اشتغل». Give the most-used pages ONE structure (title + actions bar +
   search/filter bar + one list/table), starting with tasks (4 views), task page, employees/profile. Pictures first.
3. Then: alerts bot buttons feedback («آلية الحل»/«المسؤول»), request 7 (which screen), digits rule, performance
   (one shared ping, page-only scripts), drop `?secret=`, dead MFA routes, update docs/manual.

### Do not
- Ask the owner to edit files by hand (it broke the encoding). Give a double-click tool.
- Stop python processes by name or by `app.main:app` alone; put Arabic in a .cmd; accept the bot token in chat.
- Append a new override layer to bim-ds.css (one design system; change tokens/components).
- Push to `main` before a status report confirms the install.

### End of the session (mandatory)
Write `docs/handoff/SESSION_15.md` in the same format, update `CLAUDE.md`, commit, push, and send the file to the owner
with the line: "ارفق هالملف بالمحادثة الجاية واكتب: اتبع الملف المرفق".
