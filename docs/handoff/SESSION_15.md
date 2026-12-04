# BIM Tasks — تسليم للمحادثة رقم 15

**للمالك:** افتح محادثة جديدة، اختار المستودع `bimdamascus-wq/bim-tasks`، ارفق هالملف، واكتب بس:
> اتبع الملف المرفق.

بأول رسالة قول:
- نصّبت **`BIM_Update_structural.zip`**؟ (فيها كل شي من قبل: الخط الكبير، الشريط العلوي، مجموعات تلغرام، وهيكل الصفحات الجديد). إذا إي، ابعت «تقرير حالة BIM».
- أي صفحة لسا ما عجبتك، وشو بالضبط (صورة + جملة)؟

---

## Instructions for Claude (session 15)

Owner: not technical, Syrian Arabic, short answers, exact clicks, decide yourself, REAL screenshots (demo server:
docs/dev/README.md + docs/manual/seed_demo.py; his screen ~1840 px). Read `CLAUDE.md` first (Production server paths,
sessions 13-14 and the "2026-12-04" entries). Branch to start from: `claude/clever-euler-1t9t6h` (draft PR
bimdamascus-wq/bim-tasks#4).

### State at handoff (2026-12-04)
- Server code = 19bd207 (last report 2026-12-01). `main` still 2be6883: fast-forward it to whatever the next report shows.
- Packages given since, all cumulative, NONE confirmed: `readable`, `tg_members`, `full_width`, `command_bar`,
  and the last one **`structural`** (commit 89b8856, BASE 19bd207, also 7fd54cb/91b4408/0ca94ab/ed54bbd/3f877c2/09e1bfb).
  If the installer refuses, read the release it reports and rebuild with that commit as --also-base.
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
