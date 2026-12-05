# BIM Tasks — تسليم للمحادثة رقم 15

**للمالك:** افتح محادثة جديدة، اختار المستودع `bimdamascus-wq/bim-tasks`، ارفق هالملف، واكتب بس:
> اتبع الملف المرفق.

بأول رسالة قول:
- نصّبت **`BIM_Update_overlap_fix.zip`** (تصليح الصناديق الفايتة ببعضها)؟ ابعت «تقرير حالة BIM».
- بعد التصليح: لسا في صفحة فايتة ببعضها؟ ابعت صورتها. بدك ترجع الصفحات للشكل القديم؟ قول «رجّعها».
- كبست **Start** عند البوت الجديد بالتلغرام؟ (النسخة الاحتياطية اليومية ما عم توصلك من 25 تشرين الثاني)
- بدك 3 صور لرئيسية جديدة كلياً تختار منها؟

---

## Instructions for Claude (session 15)

Owner: not technical, Syrian Arabic, short answers, exact clicks, decide yourself, REAL screenshots (demo server:
docs/dev/README.md + docs/manual/seed_demo.py; his screen ~1840 px). Read `CLAUDE.md` first (Production server paths,
sessions 13-14 and the "2026-12-04" entries). Branch to start from: `claude/clever-euler-1t9t6h` (draft PR
bimdamascus-wq/bim-tasks#4).

### State at handoff (2026-12-04 night)
- Report 21:17: server = 89b8856 (`structural`) on 8797/8798; `main` fast-forwarded to 89b8856.
- Owner was ANGRY after `structural`: «كله فايت ببعضه»; «نسخة الآن» on /security appeared then got covered. Cause:
  boxes in the height-limited sticky side column shrank (flex) and spilled over the next box — invisible on the small
  demo data. Package **`overlap_fix`** (commit 98aa66d, BASE 89b8856, 2 files: bim-ds.css + security.html) — NOT
  confirmed. Next report showing 98aa66d -> fast-forward `main`.
- If he says «رجّعها»: build a package that restores the pre-structural templates/static (tag
  `pre-structural-2026-12-04` = 5114578) while keeping the fixes (automation-center queue, /telegram-health links,
  bim-shell `/api/me` ping, overlap fix). BASE = whatever the report shows.
- Before every new look change: seed the demo with HIS volume (~80 open tasks, long titles; POST /api/tasks needs an
  Origin header) and check that no column child is squeezed (scrollHeight > clientHeight without overflow:auto).
- OPEN on his side: off-site backup + hourly security alerts fail since 2026-11-25 with «chat not found» for admin
  ابومحمدكريم = he never pressed Start on the NEW bot (526 failed queue rows; do NOT tell him to «retry all failed»).
- Desktop shortcut «تقرير حالة BIM» still not created by the installer; ask for logs\update_*.log to see why.
- Test copy data is still from 2026-10-31: he should run TEST_COPY_CREATE.cmd before INSTALL_TO_TEST.

### What `structural` did (details: docs/audit/STRUCTURAL_2026-12-04.md)
- Every page except /login re-composed (rail of count filters + data + inspector / indexed settings sections / analysis
  grid). Layout components live in bim-ds.css (`.wb*`, `.ph`, `.rbox/.rlist`, `.sheet`, `dl.kv`, `.cfg-sec`, `.an`);
  helpers `bimFacts`/`bimRail`/`bimCount` + automatic `nav.cnav[data-auto]` in bim-shell.js. Reuse them for new pages.
- Moved (tell him if he asks "where is X"): /employees and /users row buttons are in the side panel of the clicked row;
  WhatsApp/shift and last login/logout columns are there too; /workload task links appear for the selected employee.
- Restored: Telegram queue + retry in /automation-center. Fixed: dead /telegram-health links, employee 403 ping.
- Rollback: local tag `pre-structural-2026-12-04` (tags cannot be pushed; = commit 5114578 on the branch).

### Verification kit (scratchpad scripts are gone next session; recreate from docs/dev if needed)
- pytest 78 pass; route snapshot regenerated (ids only added).
- Inventory before/after = run the old commit on a second port with a copy of the same DB, compare buttons/fields/links.
- docs/dev/contrast.js: clean except the disabled «إضافة» on home (exempt).

### Do not
- Ask the owner to edit files by hand; give a double-click tool.
- Append an override layer to bim-ds.css; change tokens/components.
- Push to `main` before a status report confirms the install.
- Redesign again without a concrete complaint from him (picture + sentence).
