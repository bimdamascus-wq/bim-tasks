# BIM Tasks — تسليم للمحادثة الجديدة (تحديث شامل للنظام)

**للمالك:** افتح محادثة جديدة، اختار المستودع `bimdamascus-wq/bim-tasks`، ارفق هالملف، واكتب بس:
> اتبع الملف المرفق.

---

## Instructions for Claude

The owner is not technical, speaks Syrian Arabic, is tired after many redesign rounds: short answers, exact clicks,
no jargon; decide yourself like a senior professional (he asked for that), show REAL screenshots of the real system.

### FIRST: start from the LATEST code, not from the branch this file came from
This file was written in an OLD conversation (session 10, branch `claude/new-session-k7b05c`) that is several sessions
behind. Do NOT build on that branch.
1. `git fetch origin`. The newest work is on `origin/claude/cool-bell-14bppo` (session 12, last commit 2026-11-26,
   "CLAUDE.md: report 13:48, main = 2be6883"). `origin/main` = 2be6883 = what the server runs.
2. Check `git for-each-ref --sort=-committerdate refs/remotes/origin` for anything even newer and use the newest.
3. Start your designated branch from that newest branch (`git checkout -B <your branch> origin/<newest>`), then read ITS
   `CLAUDE.md` and its latest `docs/handoff/SESSION_*.md`. Those are the truth, not this file's history.
Things done after session 10 that you must keep: login without lockout / without Telegram login code (owner decision),
«جدول بخطوط» (SHEET v6) look chosen by the owner for every page, change_bot tool, uptime watch, user manual (docs/manual),
«تنبيه» rules from session 11 (any linked employee may log an alert; managers/list people act on others' alerts).

### Decision to get from the owner in your FIRST message (one line)
His new request (below) asks for Microsoft Fluent 2. On 2026-11-25 he chose «جدول بخطوط» for every page. Ask once:
«بدنا نكمّل على جدول بخطوط ونحسّنه، ولا منقلب كل النظام على شكل مايكروسوفت Fluent؟» — then follow his answer.

### How to do it (agreed advice, already told to him)
- Step 1 only, then show him: written audit (duplicated pages/dashboards, dead code, inconsistencies — use the page-usage
  numbers from the status report "[pages opened, last 30 days]"), ONE central design system (tokens, type, spacing, tables,
  buttons, forms, dialogs, toasts, states), and the UNIFIED dashboard (old `/` command_center + new `/v2` home merged,
  every indicator/action kept, by role). Screenshots before/after.
- Then page by page, most used first (usage report): tasks, task page, employees/profile, alerts, my-team, recurring,
  reports, settings; old page retired only after parity is checked (snapshot tests + a browser comparison like docs/dev/cmp.js).
- Every package: tests green (build_update gates on pytest), INSTALL_TO_TEST first. Tell him to refresh the test copy
  (`TEST_COPY_CREATE.cmd`) before the first install — its data is from 2026-10-31.
- Do not touch data; backups (hourly, daily, off-site Telegram) and installer rollback already exist — keep them.
- Real data only: no fake numbers, no placeholder buttons.

### The owner's request (verbatim, 2026-11-29)
Enterprise System Modernization & Microsoft-Level UI/UX Redesign. Act as a Senior Enterprise Software Architect, Principal
UI/UX Designer and Full-Stack Engineer with Microsoft's standards. The system grew through many incremental updates:
inconsistent interfaces, duplicated dashboards, fragmented features, clutter. Audit, reorganize, modernize and refine the
whole system into one world-class enterprise application.
1. Audit: codebase, architecture, database, interfaces, modules, workflows; duplicated/obsolete parts, inconsistent layouts,
   redundant pages, tech debt; dependencies; document old and new dashboards; preserve valuable functionality.
2. Dashboard consolidation: one unified dashboard keeping all essential indicators, statistics and controls of both; no
   duplication/clutter; clear hierarchy; KPI cards, meaningful charts, status indicators, activity summaries; by role and
   permission; retire the legacy dashboard only after verified parity.
3. Microsoft Fluent Design 2 (Microsoft 365, Dynamics 365, Power BI quality): clean enterprise look, consistent typography
   and spacing, restrained palette, modern sidebar + top bar, Fluent-style icons, structured cards, professional tables and
   advanced filtering, subtle shadows/borders, consistent buttons/forms/dialogs/notifications, loading/empty/success/
   warning/error states, responsive desktop/tablet/mobile, readability and accessibility. No excess colour, oversized cards,
   gradients, decorative animation or template look; one mature product, not separate pages.
4. Unified design system: tokens, typography, spacing, icons, buttons, inputs, tables, filters, cards, charts, modals,
   notifications, navigation, status indicators — applied to every page without exception.
5. Navigation: logical sections, related features grouped, no duplicate menu entries, fewer steps, quick access to
   important functions, consistent page structure, clear titles and breadcrumbs.
6. Arabic/RTL first-class: full RTL, professional readable Arabic type, correct alignment of menus/tables/forms/icons,
   consistent terminology, no broken mixed Arabic/English layouts, correct numbers/dates/currency.
7. Architecture: refactor duplicated/complex code, modular and maintainable, clean structure, shared components and styles,
   faster frontend/backend, better error handling, remove obsolete code only after confirming no dependencies, keep
   integrations, APIs and workflows compatible.
8. Security and data: keep all records, history, business logic, accounts, roles, permissions, reports, calculations,
   integrations; never reset/delete production data; no new vulnerabilities; verified backup first; rollback strategy;
   test everything before production.
9. Performance/UX: faster pages, fewer API requests, better queries, usable large tables, smooth navigation, less
   complexity, frequent actions quick.
10. Strategy: audit -> find inconsistencies -> plan -> design system -> consolidate dashboards -> modernize remaining
   modules -> refactor/optimize -> functional, security and regression tests -> verify data integrity and permissions ->
   production-ready version. Not cosmetic; do not rebuild from scratch unless necessary and approved; no fictional data or
   non-functional elements; implement in the existing project, not just recommendations or mock-ups.
11. Final report: issues found, improvements, dashboard consolidation, refactored modules, legacy safely retired,
   performance gains, test results, remaining risks, before/after screenshots.

### End of the session (mandatory)
Write the next `docs/handoff/SESSION_<n>.md` in the usual format, update `CLAUDE.md`, commit, push, and send the file to
the owner with the line: "ارفق هالملف بالمحادثة الجاية واكتب: اتبع الملف المرفق".
