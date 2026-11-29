# BIM Tasks — تسليم للمحادثة رقم 13

**للمالك:** افتح محادثة جديدة، اختار المستودع `bimdamascus-wq/bim-tasks`، ارفق هالملف، واكتب بس:
> اتبع الملف المرفق.

بأول رسالة قول:
- جرّبت **`BIM_Update_fluent_9req_c.zip`** عالنسخة التجريبية؟ نصّبته عالحقيقي؟ إذا إي، ابعت «تقرير حالة BIM».
- شو رأيك بالرئيسية الجديدة؟ في رقم أو زر ناقص؟
- بتستعمل «المتابعة» ولا «متابعة الفريق» ولا قائمة الشغل بالرئيسية؟ (لنوحّدهن بواحدة)
- رجعوا الناس كبسوا Start عالبوت الجديد؟ (رسائل «chat not found» من 26/11)

---

## Instructions for Claude (session 13)

Owner: not technical, Syrian Arabic, tired after many redesign rounds. Short answers, exact clicks, decide yourself
(he said «مش عم تستنى» when asked to choose), real screenshots (demo server + Playwright, docs/dev/README.md,
docs/manual/seed_demo.py + data_demo.py). Read `CLAUDE.md` "Session 13" and `docs/audit/AUDIT_2026-11-29.md` first.
Branch: `claude/blissful-hypatia-k8x8yn` (= session-12 branch `claude/cool-bell-14bppo` + this session).

### State at handoff (2026-11-29)
- Server (last report 11-26) = 2be6883 (`no_lock`). `main` = 2be6883.
- Given: **`fluent_9req_c`** (commit 19bd207, also_base b642669 too; also_base c3c4020 because fluent_step1 WAS installed; replaces `fluent_step1` c3c4020, never installed; BASE 2be6883, also_base 08f294d 8e6a0d4; cumulative: e7b3181 subtitles, 8e6a0d4
  launchers, this session). NOT confirmed. When a report shows its commit on 8797: fast-forward `main` to the branch.
- Owner was told to refresh the test copy first (TEST_COPY_CREATE.cmd, data from 10-31), then INSTALL_TO_TEST.cmd.

### Done this session
- Owner's sheet of 9 requests (f9b09a8, see CLAUDE.md «Session 13» last item). Ask about request 7 (which screen).
- Decision (for the owner): keep «جدول بخطوط» and build it on Microsoft Fluent 2 rules.
- `app/static/bim-ds.css` rewritten as ONE design system (tokens + components + page blocks), the 8 override
  layers deleted. Base element rules in `:where()`; never add `!important`/`html body.ds`/`:not(#_)` layers again —
  change the token or the component.
- One home at `/` for admin/deputy/supervisor (supervisor scoped), merging old `/` and `/v2` home. `/v2/*` → 307
  redirects. Login → `/`. Menu in sections. Dead: icons3d, Cairo, v2 files.
- Tests 72 green; cmp.js parity clean for boss/samer/ahmad; contrast clean; phone 400 px no horizontal scroll.

### Next steps (page by page, most used first, one package each)
1. Read the report, fast-forward `main`. Ask what he thinks of the home.
2. /tasks (4 views) and /task/{id}: Fluent command bar, filters as a filter bar, fewer primary buttons on the
   task page (status buttons → one segmented control).
3. Employees/profile, /my-team, /alerts, /recurring, reports, settings pages.
4. Merge /follow + /my-team + home queue after his answer. Digits rule (audit #10), one shared ping, page-only
   scripts (audit #13/#14). Remove `?secret=` and dead MFA routes.
5. Update the PDF manual (docs/manual/build.py) once pages settle — current manual shows the old look.

### Do not
- Stop python processes by name or by `app.main:app` alone (other systems on this server).
- Put Arabic text in a .cmd file.
- Ask for or accept the bot token in chat.
- Push to `main` before a status report confirms the install.
- Stack a new CSS layer over bim-ds.css.

### End of the session (mandatory)
Write `docs/handoff/SESSION_14.md` in the same format, update `CLAUDE.md`, commit, push, and send the file to the owner
with the line: "ارفق هالملف بالمحادثة الجاية واكتب: اتبع الملف المرفق".
