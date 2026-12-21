# AsterBraid

A Claude Code harness that verifies work from multiple agents in their own worktrees and weaves it together. The name means braiding stars (aster).

A template using the autonomous development engine of `autonomous-parallel-dev` unchanged, with a control screen added through the Claude Code Mod (`asterbraid-dashboard`).
The user **talks to one manager**, seeing other agents' activity and overall progress in a Pane within Claude Code.
Review and approve pre-implementation deliverables as before via preview HTML in a browser. Agents make judgments; **the program enforces state, assignment, merging and approval records.**

## Quick start
1. Install: `uv run --no-project python <template>/asterbraid-en/asterbraid.py install <project folder>` (shows proposed changes and asks; see [Usage](#usage) below).
2. In project folder (repository root), run `claude --agent manager`. On first run, manager shows initial setup and asks for confirmation.
3. Give requirements in a document (e.g. `docs/design.md`) or conversation. Say "Organize it as requirements, show me, and proceed after confirmation."
4. See progress in control Pane (`/asterbraid`). Answer preview approvals/decisions using buttons in tab 4 or in conversation with manager. To delegate overnight, use tab 7 [Away].
5. On finish, manager writes final report in `docs/asterbraid/reports/`. Check the `integration` branch and apply to `main` yourself.

## Prompt edition and Pane language
- This folder contains the English prompts. The Korean prompt edition is [asterbraid](../asterbraid/).
- Select an edition at installation and normally update with `asterbraid.py` from the same edition. Use the explicit `--switch-language` procedure below to switch editions. Legacy installation records without a language field are treated as Korean.
- In the Pane, select Korean (default) or English in **Commands → Display language**. The selection is saved and does not change prompts or task state. User-authored documents and original engine diagnostics are not translated. Historical activity entries keep the language used when recorded. The manager receives built-in approval notifications in the installed prompt edition.
- Installation refuses a detected opposite-language prompt even without an installation record, and refuses either source template as an install target.

## Flow
```mermaid
flowchart TD
    IN["User: asterbraid.py install · update · rollback<br/>(new/existing project, backup before changes)"] -->|"Once"| BS["manager: initial setup (asterbraid-bootstrap)<br/>(git init) · fill CLAUDE.md TODO · verify.config · .gitignore<br/>→ confirmation → integration · baseline tests · sched init<br/>For existing code, researcher creates map (MAP) and conventions (CONVENTIONS)"]
    BS --> M
    U["User"] <-->|"Conversation · decisions"| M["manager<br/>Judgment · explanation · coordination<br/>End turn if nothing to do"]
    U -.->|"Control · approval · decision · away buttons"| P["asterbraid-dashboard<br/>Pane · /asterbraid"]
    U -.->|"Review"| H["Preview HTML<br/>previews/index.html"]
    M -->|"sched command"| S[("sched.py<br/>State · dependencies · decisions · slots · verifier assignment")]
    P -->|"Only user clicks<br/>sched command (argv)"| S
    S -->|"dashboard.json<br/>(read-only snapshot)"| P
    S -->|"dashboard"| H
    S -.-> R["researcher<br/>Research · blocker diagnosis"] & A["architect"] & D["designer"]
    R & A -->|"Result documents (requested deliverables)<br/>manager copies if only report arrives"| DOC[("docs/asterbraid/<br/>Research · design · map · conventions")]
    DOC -->|"Research/design only: done --close"| M
    A -->|"design.md contract<br/>Acceptance test list"| DR{"Design review (deep)<br/>verifier · off/ask possible"}
    DR -->|"FAIL → redesign"| A
    DR -->|"PASS"| IM
    S -->|"Per free slot"| IM["implementer ×N<br/>Own worktree"]
    IM --> V{"verifier (assigned count only)<br/>Contract · preview · tests · simplicity"}
    V -->|"FAIL → RETRY"| IM
    V -->|"PASS"| G{"integrate.py<br/>Temporary worktree"}
    G -.->|"Wait if merge-only blocking decision is open"| U
    G -->|"MERGED"| B["Integration branch"]
    B -.->|"User decides"| MAIN["main"]
```
- Pane **only reads** snapshots. The only state changes are approvals/revision requests/decisions/away/design review settings/slots/pause directly clicked or entered by a user in the Pane or `/asterbraid`, which undergo the same checks in `sched.py`.
  Other `sched.py` commands run by Mod itself are read-only `snapshot` (once on startup if missing) and `dashboard` (`/asterbraid preview`).
- Only tasks waiting for preview approval or decision stop. Independent tasks continue research, implementation, verification and integration.

## States
Same as `autonomous-parallel-dev` (14 states, transitions not in table refused). Two additions:
- Tasks tied to **open user decisions** (`sched decide`) refuse start/integration regardless of state. Released by response or cancellation.
- **Pause** (`sched pause`) blocks only new assignments (`start`). Running agents, verification and integration continue.

## Differences from autonomous-parallel-dev
| | autonomous-parallel-dev | asterbraid |
|---|---|---|
| Scheduler/integration/verification engine | Baseline | Same engine + extensions below (`verify.py` same file) |
| Progress view | Manager reports, `sched status`, HTML | + Control Pane within Claude Code (7 tabs, operates with buttons), status line |
| User decisions | `block`/`unblock` and conversation | Structured decision record (options, pros/cons, recommendation, response). Only tasks tied to a decision stop |
| Preview approval | Approve latest version | Approve by viewed version/hash. Refused if file changed or newer version exists |
| Preview dashboard | HTML inside Python | Separate screen source in `.claude/previewUI/`. Search, screen size, version comparison |
| Designer skills | Preload `frontend-design` (required) | Preload `preview-workflow`. Choose design skills if available (optional) |
| Agent ↔ task | None | Link via marker from `start`; "Unlinked" if missing |
| Anomaly detection | None | Long stages (scheduler), stalls/repeated failures/ghost slots (Mod). Warn only; manager judges |
| Initial settings | Human prepares TODOs, test settings, `.gitignore`, integration branch | With template + design document, manager prepares and gets confirmation |
| Design | Architect only for deep profile (high risk) | `--needs-design [light\|standard\|deep]` independently of risk. Architect writes contracts (interface/data/errors) and task breakdown in `architecture-design` format for each depth |
| Research/design-only tasks | None | `start` specifies deliverable path (`output`), complete without implementation with `sched done ID --close --notes …` |
| Cleanup | `sched cleanup` | + `--dry-run` shows worktrees/branches to delete first. Also removes old worktrees before rework and `.asterbraid-tmp/<ID>` in main checkout |
| Dependency change | None (cancel/re-register) | `sched deps ID --set A,B` (before implementation, cycle check). Tasks with approved previews cannot be cancelled without `cancel --force` |
| Existing project | Prepare manually | `asterbraid.py install` merges existing files without discarding them; initial setup checks baseline tests first |
| Requirements | Claude Code | Verified with Claude Code 2.1.331 (Mods API early access) |

Choosing: if Mods cannot be used or you need only a stable engine without screen, use `autonomous-parallel-dev`. Use this template if user converses, monitors progress and frequently decides/reviews.

## Structure
```
asterbraid.py                               Install/update/check (run in template, not copied into project)
CLAUDE.md                                   Project rules (fill TODO, @.claude/asterbraid.md at end)
.claude/asterbraid.md                       Harness rules (changed by update)
.claude/asterbraid.lock.json                Installed file hashes (created on install)
.claude/settings.json                       Permissions, Hooks, enable Mod (enabledPlugins)
.claude/hooks/sched.py                      Scheduler commands (+ decisions, pause, priority, away, design review)
.claude/hooks/sched_store.py, sched_rules.py, sched_view.py   Storage/locks/git / state rules / metrics/snapshot (imported by sched.py)
.claude/hooks/integrate.py                  Integration engine (+ refuse pending decisions, snapshot after integration)
.claude/hooks/verify.py                     Test verification (same file in all templates. Test same tree once at a time; later execution waits and uses recent result for same tree)
.claude/hooks/auto.config.json, verify.config.json
.claude/agents/                             manager, researcher, architect, designer, implementer, verifier
.claude/skills/asterbraid-dashboard/        Control Mod (Claude Code plugin, auto-loaded)
.claude/skills/preview-workflow/            Preview creation/registration/review skill
.claude/skills/architecture-design/         design.md formats/rules by depth (deep checklist in references/)
.claude/skills/asterbraid-bootstrap/        Initial setup and verify.config.json keys (manager invokes once)
.claude/skills/asterbraid-procedures/       Blocker diagnosis/intermediate handoff/final report (manager invokes when needed)
.claude/skills/project-intro/               Project introduction (researcher writes from map on user request)
.claude/previewUI/preview.html              Preview dashboard screen source
```
All AI tool source/settings are in `.claude/`; runtime state/results in `.git/claude-auto/` (outside repo, not committed).
```
.git/claude-auto/  state.json  dashboard.json(snapshot)  integration-log.jsonl  integrate-<ID>.log(integration test failure log)  previews/index.html  previews/<ID>/vN.html
```
If integration passes all tests in temporary worktree, it records the result as verification state of main checkout. The main checkout's Stop Hook does not rerun same tree.
`next`/`status` warn if more than 3 integrations accumulate after updating INDEX Remaining Work table. Assigned paths for implementation in progress can only expand (`paths --reason`, refused if overlap another task).
Resubmitting same commit retains verification evidence. Changing only verify settings `timeout_s`/`lock_wait_s` does not invalidate evidence.
Temporary agent scripts/inspection files are in `.asterbraid-tmp/<ID>/` per checkout (`sched notes-dir ID`). Ignored by git (`.git/info/exclude`) so they do not block commit/submission/cleanup, and isolated implementer can write them within worktree.
Commit formal regression tests in project `tests/`, etc.; temporary folder holds only one-off reproduction/browser inspection/logs. When manager runs `cleanup --dry-run` → `cleanup` at end, temporary material of completed tasks is removed (in-progress/blocked preserved; empty parent folder may remain). Git ignore does not guarantee exclusion from build/test discovery, so tools scanning entire project exclude this temporary folder.
Mod is placed in `.claude/skills/` rather than `.claude/mods/` because the only project plugin location Claude Code reads automatically is `.claude/skills/<name>/` (does not read `.claude/plugins/` either).

## Usage
Keep `asterbraid.py` in template and run pointing to project folder (`python` also works instead of `uv`).
Shows changes and asks whether to apply (`y`). Use `--yes` to apply without asking. Relative paths are based on command execution folder.
```
# Run from template repository (point to project folder)
cd <template location>
uv run --no-project python asterbraid-en/asterbraid.py install <project folder> # shows changes and asks whether to apply

# Run from project folder (current folder = .)
cd <project folder>
uv run --no-project python <template location>/asterbraid-en/asterbraid.py install .

# Other commands (same for both methods)
… asterbraid.py update <project folder>   # apply new template version (preserve edited files)
… asterbraid.py check  <project folder>   # check installation (also checks git/uv execution)
… asterbraid.py rollback <project folder> # undo last install/update
```
- Copy harness files (agents/hooks/skills/`.claude/asterbraid.md`). If other files with same name exist, do not overwrite; notify.
- Keep existing values in `settings.json`, add only harness permissions/Hooks/Mod. Treat Hooks with same matcher and execution command as same, preserve project timeout etc.; if same command registered multiple times keep only first (`check` reports duplicates). Delete retired permission rules previously installed by harness (e.g. `git remote *` which asked for even read commands). Add only missing lines to `.gitignore`, only one `@.claude/asterbraid.md` line at end of existing `CLAUDE.md`.
- `update` changes only unedited harness files. Does not touch project settings (`verify.config.json`, `auto.config.json`).
- Back up original before changes in `.claude/asterbraid.backup/<time>/` (last 3, gitignored). On partial failure (files locked, etc.), restore all and allow return to previous state with `rollback`.
- Requirements: git, [uv](https://docs.astral.sh/uv/) (Hook/sched run with `uv run --offline`. First time: `uv python install 3.12`). `check` warns if missing. Do not put PATH in `settings.json`.
- You can ask Claude in project "Install using asterbraid-en" (settings changes may trigger approval).

### Update
1. Get new template (`git pull`).
2. **Do not update while manager is working.** Click [Pause new assignments] (`sched pause`) in Commands tab and wait until running agents finish (control header `Running 0`).
   If changed during work, already spawned agents use old instructions while Hooks use new code, which may diverge.
3. `asterbraid.py update <project folder>` → see proposed changes, then `y`.
4. Commit changed harness files on integration branch (`git add .claude CLAUDE.md .gitignore` → `git commit -m "chore: asterbraid update"`, update provides guidance).
   In-progress task worktrees use old harness until receiving with `sched sync`. Old sched refuses to change state written by new sched (starting from next update).
5. Close manager session and open a new one (`claude --agent manager`). Agent instructions and Mod read at session start. Then [Resume assignment] (`sched resume`).
   If existing project lacks code conventions doc, `attention` in `next` notifies; manager creates one researcher task.

| What update changes | What it leaves |
|---|---|
| Unedited harness files: `.claude/agents/`, `.claude/hooks/*.py`, `.claude/skills/` (including Mod), `.claude/previewUI/`, `.claude/asterbraid.md` | Edited harness files (notify, no overwrite), `CLAUDE.md` (check only one import line), `verify.config.json`/`auto.config.json` |
| Add harness permissions/Hooks/Mod entries to `settings.json` (keep existing values) | Personal settings e.g. `settings.local.json`, existing `.gitignore` lines |
| Add missing lines to `.gitignore` | `docs/asterbraid/` (AI documents), `.git/claude-auto/` (task state/decisions/previews), task branches/worktrees |

### Switch the prompt edition of an existing installation

Run the installer of the **destination edition** from the template repository.

```bash
# Korean to English
uv run --no-project python asterbraid-en/asterbraid.py update "<project folder>" --switch-language
# English to Korean
uv run --no-project python asterbraid/asterbraid.py update "<project folder>" --switch-language
```

1. Update the template, review and commit or separately back up existing changes on the project's integration branch in the main checkout. If the project has no installation record, first run `install` using its original edition.
2. If the scheduler is initialized, run `sched pause` and wait for all research, design, preview, implementation, verification and integration work to finish. Pending tasks, approvals and decisions can remain. **Close all Claude Code agents and manager sessions.** The installer checks state and locks but cannot detect every external process or atomically prevent concurrent execution.
3. Run the switch command and review the source/destination edition and proposed changes. Non-interactive invocation only previews. Enter `y` in an interactive terminal or use `--yes` to apply non-interactively (this does not bypass safety or conflict checks).
4. An edited harness file or an untracked conflicting file **blocks the entire switch**. Back up custom instructions separately, restore the original installed harness, switch, then review and reapply the necessary custom instructions. Do not combine switching with `--replace`. Separate user files outside conflicting managed paths stay intact. Linked managed paths (symlinks or junctions) and invalid installation records block switching.
5. Check with the destination edition's `asterbraid.py check <project folder>`. Existing role models, project settings (normal update merge policy), code, user documents, task state and Pane language are preserved rather than translated. A partial apply failure restores backed-up files including the installation record.
6. Review and commit the changed harness files and `.claude/asterbraid.lock.json` on the integration branch. Run `sched sync ID` in outstanding task worktrees, resolve conflicts and verify. Reopen the manager and run `sched resume`.
7. To undo, close the sessions and run `asterbraid.py rollback <project folder>`. This restores the original edition and lock. If already committed/synchronized, commit the restoration on the integration branch and sync worktrees again. If switching also updates an older runtime version, verify or roll back before the new engine writes task state.

Pane display language is independent of the prompt edition. Live switching, automatic semantic merging of custom prompts and automatic worktree overwriting are not supported.

### Troubleshooting
- `asterbraid.py check <project folder>`: checks missing files, modified harness files, whether git/uv/`uv run --offline python` run.
- `asterbraid.py rollback <project folder>`: return to before last install/update. Last 3 originals in `.claude/asterbraid.backup/<time>/` (gitignored).
  On partial update failure, automatically restore. Task state (`.git/claude-auto/`) and AI documents are not backed up/restored (update does not touch them).
- If Pane not visible: check if opened in repo root, folder trust approved, `asterbraid-dashboard@skills-dir` enabled in `/plugin` Installed tab. `/asterbraid open`.
- If header shows `■ Stuck`, follow reason on line (decision/approval to answer, all blocked, manager has not assigned). Expand blocked task in tab 2 to see reason/design doc.
- Projects previously installed with other templates (e.g. `continuous-parallel-dev`) leave same-name harness files as "Needs confirmation". If not edited, use `update <folder> --replace` to back up and replace (restore via `rollback`). Since project settings (`settings.json`/`verify.config.json`/`auto.config.json`/`CLAUDE.md`) are not replaced, clean up previous harness workflow in `CLAUDE.md` manually.
- Check latest harness via `check`. `template` in `.claude/asterbraid.lock.json` is only the template commit name at last install/update, not sufficient to judge file version.
  Windows installs before 9e15a71 hashed line endings as-is. Current update recognizes those records as same file and records again with new method after applying.
- Claude Code `/tui` screen switching can be blocked while background agents run (Claude Code limitation, harness cannot change). Change control layout in tab 7 [Layout] (auto/narrow/wide).
- `_unowned_worktrees` in `cleanup` output are agent worktrees not tied to tasks. Do not delete because they may contain uncommitted files. After checking, remove directly with `git worktree remove <path>`.
- Apply to `main`: check final report and run `uv run --no-project --offline python .claude/hooks/finalize.py --target main` (preview) → `--apply`. Fast-forward only if verification/integration finished, no push.

### Known limitations
- **Even document-only changes run the full test suite three times** (implementer → verifier → integration). If program cannot accurately distinguish document-only changes, code may integrate without verification, so not reduced without actual test. Pure explanatory documents can use `--risk low` registration (skip research/design), reducing only earlier stages.
- Delegate-all decisions were actually checked in e2e10 (decision adoption 12 seconds, preview approval 40 seconds, zero user answers). Parallel assignment among implementations (depend only on contracts) changed instructions only and not actually tested.

Manual install also possible (when installer cannot be used):
1. Copy template `.claude/` and `CLAUDE.md` to project root. If same-name files already exist, merge instead of overwrite:
   Add template `permissions`, `hooks`, `enabledPlugins`, `worktree`, `env` entries to `.claude/settings.json`;
   append only `@.claude/asterbraid.md` line to existing `CLAUDE.md`; add `.claude/settings.local.json`, `.claude/worktrees/`, `.playwright-cli/` to `.gitignore`.
2. Use `asterbraid.py check <project folder>` for missing items. To use `update` later, run `install` once (same files stay, only record added).

After installation:
1. Add design/requirement docs (e.g. `docs/design.md`) or provide them through conversation. Need not be a git repo (manager runs `git init`).
   For existing projects, commit or put away uncommitted changes (initial setup asks instead of committing mixed changes).
2. Open new Claude session and start with `claude --agent manager` **from repository root**. Approve folder trust on first run.
   Mod loads without `--plugin-dir` (`asterbraid-dashboard@skills-dir` in `/plugin` Installed tab. Pane auto-opens in wide terminal).
3. Manager performs **initial setup** once: examines docs/code, summarizes and confirms values for TODOs in `CLAUDE.md`, `verify.config.json` (test command, etc.), language-specific `.gitignore` lines,
   switches to `integration` then commits (does not commit on `main`), runs full tests once on current code, then `sched init`.
   If existing tests fail, all integration blocked, so get decision on fixing first. Design decisions then opened via `sched decide`.

Afterwards monitor in Pane; manager asks when decision/review needed. At finish, check `integration` and apply to `main` yourself.
If you want to fill settings yourself, fill TODOs/`verify.config.json` and run `git switch -c integration` before startup; manager skips setup.

Disable Mod: `{"enabledPlugins": {"asterbraid-dashboard@skills-dir": false}}` in `.claude/settings.local.json`. Development continues unchanged.
To open just one session with a Mod from another folder: `claude --agent manager --plugin-dir ./.claude/skills/asterbraid-dashboard`.

## Control screen (asterbraid-dashboard)
```
 ✦ ASTERBRAID shop · integration 3f2a1c9                      ✧ Live · changed 2m00s ago
 Progress ████░░░░░░░░░░ 4/12 completed 33% (by task count)
 Running 3 · Assigned 4 · Verifying 1 · Merge queue 0 · Execution unconfirmed 1 · Context 41%
 ☾ Away · auto-approve previews  → Return in tab 7 Commands
 ▶ User's turn: preview approval 1 · decision 1  → tab 4 Approvals/Decisions
 ⚠ implementer API-2 no tool calls for 12m00s
 ─────────────────────────────────────────────────────────────────────────────────────
  1 Overview   2 Tasks   3 Agents   4 Approvals/Decisions 2   5 Git/Metrics   6 Activity   7 Commands   8 Remaining Work 3   ← keys 1–8
 ── Tasks ──────────────────────────────────────────────────────────────────────────────
 ● API-2    Implementing  Payment API                            implementer · 14m02s
 ? UI-1     Awaiting approval Payment screen                     v2 awaiting review
 ── manager · strategy · PAY-1 ────────────────────────────────────────────────────────
 Integrate payment API first, then start screen after approval
```
- Header above all tabs. Upper-right star (· ✧ ✦ ✧) twinkles one step each time Mod checks snapshot file (default 1 second, Commands tab Refresh − +).
  Even if numbers unchanged, moving indicator means automatic refresh is alive; scheduler state has not changed. "Changed" means last snapshot change.
- Layout: **mini** (two-line summary) inline above prompt, **wide** (agent column beside table) docked width ≥100 columns, otherwise **compact**. Korean characters count as two columns when truncating.
- State shown in symbols (✓ ● ◎ ? ✗ ↻ ⇢ ⏸ ⚠) and text along with color. Completion percentage based on task count, not effort.
- Same text rules in all tabs: three levels of subheading `── Title ───` separator, body, dim description. Do not truncate task IDs; shorten titles instead.
- "Running" = actual subagents observed in session; "Assigned" = sched.py slot occupancy. If different, show "Execution unconfirmed".
- If unable to read snapshot, keep prior screen and show "Refresh failed" and reason. Do not convert read failure to task failure/completion.
- If nothing running or startable and unchanged for over 2 minutes, header shows reason like `■ Stuck for 13h38m — User response needed: decision D-2 · approval UI`.
- Status line: `Autonomous completed 4/12 · Running 3/Assigned 4 · Response needed 2 · Warnings 1`. Context % is main session (manager), warning color at ≥80%. Mod calls no model, consumes no tokens.

| Tab | Content |
|---|---|
| Overview | In-progress table (state, phase, agent and elapsed time or wait reason; completed count only), manager explanations, bottlenecks, recent changes |
| Tasks | List (in progress/waiting/blocked first, completed/cancelled collapsed; expand for last 20 with time/tokens. Small changes marked small. Click to see assigned paths/criteria/design depth/review results (PASS/FAIL, reviewer, findings), [View design/research document] to read `docs/asterbraid/` notes in Pane) / timeline |
| Agents | Tree by task. Tasks with running agents → waiting teammates only → ended (collapsed); within task running → waiting → ended. Columns: role, phase/round, working time, tools, tokens, last tool (omit from right when narrow). Reason teammates remain on completed tasks (tasks using contract), runs without marker "Unlinked" |
| Approvals/Decisions | Things needing answer at top: open decisions (options/pros/cons/recommendation/select buttons, "Wait for merge only"/"Decide directly", [Alternative/comment] entry → one more confirmation → `decide comment`: decision stays open, collapses below into Reviewing comments (excluded from user's turn count; expand/select immediately with [View options/select now]), manager reopens including that option (`decide add --replaces ID`, ↺ incorporated comment). Decisions with comments not adopted from recommendations even during delegation) → pending previews (open/approve/revision entry → one more confirmation) → decisions made automatically while away (last 3, [Show all]/[Keep all]/[Keep]/[Reconsider]) |
| Git/Metrics | Integration branch HEAD, task branches and verification counts, integration queue, recent results, scheduler metrics and Mod observations (concurrency, tokens, estimated session cost) |
| Activity | State changes, integration results, decisions, agent starts/ends, tool refusals, warnings. Show only errors/warnings |
| Commands | Buttons/selectors: refresh, browser dashboard, layout, close Pane, refresh interval −/+, color (theme/night/campfire/forest/rose/charcoal/paper), display language (Korean/English), user decision delegation (direct/away/all with apply), design review (off/deep only/ask each deep), pause/resume new assignments, concurrent limits per pool −/+. Task priority ▲/▼ in Tasks tab by expanding unassigned task. Below, equivalent `/asterbraid` commands |
| Remaining Work | Work not yet registered as tasks (`## Remaining Work` table in `docs/asterbraid/INDEX.md`), grouped by kind: user actions, things to decide next, follow-up task candidates, roadmap. With source (file/section). Read-only (manager edits on final/intermediate handoff). End of Overview/Tasks tabs: `☰ N remaining work items → tab 8 Remaining Work` |

## Commands (`/asterbraid`)
Execute immediately without calling a model (even while manager responds).
| Command | Behavior |
|---|---|
| `/asterbraid`, `open` / `close` | Open/close Pane (development continues) |
| `status` `tasks` `agents` `decisions` `git` `activity` `commands` | Corresponding tabs (`queue`/`timeline` Tasks, `metrics` Git/Metrics, `errors` Activity) |
| `preview` / `preview ID` / `preview ID v2` | Recreate dashboard and open in default browser / task's latest / specific version |
| `refresh` | Recreate and read snapshot |
| `layout auto\|mini\|compact\|wide` | Layout |
| `approve ID v2` / `revise ID v2 feedback` | Approve viewed version (with hash) / request revision |
| `decide D-1 A [note]` | Record decision |
| `pause [reason]` / `resume`, `limit POOL N`, `priority ID N` | Pause/resume new assignments, slots, priority |
| `unblock ID` | Unblock (sched.py returns to rework/ready). Also button when expanding blocked task in Tasks |
| `away [previews]` / `back` | Enable away (including auto-approval of previews) / return |
| `rate 1\|2\|5\|10` | Refresh interval (seconds). Selection persists to next session |
| `review off\|deep\|ask` | Design review off/deep only/manager asks each deep |
| `palette theme\|night\|campfire\|forest\|rose\|charcoal\|paper` | Color: terminal theme (default, works with light terminal) / night (navy) / campfire (warm brown) / forest (green-gray) / rose (purple-dark) / charcoal (grayscale) / paper (light ivory). All ≥7:1 body and ≥4.5:1 rest. Previously selected Dracula/Nord/Catppuccin/Slate read as night |

Browser opens via Windows `explorer.exe` (if missing from PATH, `C:\Windows\explorer.exe`), macOS `open`, Linux `xdg-open` (no shell). If cannot open, show reason and full file path.

## User decisions
When manager encounters significant choice, opens a decision (`sched decide add`, options/pros/cons/recommendation/reason/affected tasks) and asks via `AskUserQuestion`.
User answers by conversation or clicks Pane option. Only actual response is recorded (`--by user|tui`), answered decisions cannot be changed (open new decision).
- Decisions normally stop both start and integration of tied tasks. `--hold merge` decisions (e.g. data changes such as schema additions that can be implemented/tested with temporary data) proceed with implementation/verification and wait only for merge. Can integrate as soon as answered in morning.
- Decisions the user reserved ("I will decide") are opened with `--ask-user`, not decided automatically even while away.
- Harness/tool problems (conflicting instructions, refusal to write outside worktree, etc.) are not escalated as user decisions. Manager assigns blocker diagnosis to researcher; if no other method, block only that task and continue others.
Open decisions and responses also appear in dashboard HTML.

### Away (overnight delegation)
Click [Away] or [Away + auto-approve previews] in Commands tab and leave (`sched away [--previews]`).
- Meanwhile manager chooses recommended ui/ux/direction/architecture/requirements decisions (`decide adopt`, `by away`) and continues. With `--previews`, approves latest previews too.
- Program refuses dependency/breaking/environment/data/limit decisions and waits for user. Untied tasks continue.
- During away/delegate-all, ask rules in `settings.json` (rebase, `reset --hard`, `branch -D`, remote changes, `.claude/` edits) are moved to deny in personal `.claude/settings.local.json` (gitignored).
  Permission prompts stop entire session (Silo: 10 hours 45 minutes at `git remote` prompt). Manager records refused actions in Remaining Work table as user actions.
  [Return]/direct decisions remove only deny rules inserted by harness (preserve user's rules). Claude Code reads changed settings without restart.
  Only ask-listed rules change. Commands absent from allow/ask and ask rules in global settings (`~/.claude/settings.json`) still ask. Add commands prompted during delegation to allow after return.
  If delegation was already enabled before update, select delegation mode again once in Commands tab to apply.
- On [Return], decisions made while away appear at top of Approvals/Decisions. [Keep] or [Reconsider] (reopens with same choices; manager registers follow-up for already completed tasks).

## Preview approval
- Designer follows `preview-workflow` to create single-file HTML and register with `sched preview`. Each version has `previews/<ID>/vN.html` and SHA-256.
- Approval uses viewed version and hash: `sched approve ID --version 2 --sha <first 12 chars>`. Pane/`/asterbraid` adds them automatically.
  Only latest version can be approved (if old alternative needed, designer registers as new version). Refuse differing hash or file changed since registration.
  Revision request also only for latest version (prevents stale screens). If `--version` omitted, assume latest, always check file hash.
- Pane approval records immediately. If same manager session is waiting and an approved task is assignable, notify once 15 seconds after last approval (batch up to 30 seconds from first approval). Do not interrupt during execution/permission wait.
- In auto-approval records, [Request revision] possible regardless of decision mode. Before implementation, release approval and prepare new version. If implementation started, retain existing state and leave for manager follow-up review.
- Preview files registered/opened only as `.html`/`.htm` (avoid running other formats via OS defaults).
- Approved version hash is part of verification criteria. If approval changes, previous verification evidence invalid. Approval record also stores time/who/criteria hash at time (for record).
- Dashboard is read-only. No approval buttons or local server. Show previews only in `sandbox="allow-scripts"` iframe so preview code cannot reach dashboard or approval.

## Attach comparison screen to UI decision

Can attach a single HTML inside project to an open `ui` decision. Example: `uv run --no-project --offline python .claude/hooks/sched.py decide attach D-110-r1 --file .asterbraid-tmp/D-110/compare.html`.
Only decisions with attachments show [Open comparison] in Pane and browser dashboard (regenerate already-open browser dashboard). Comparison is reference only and does not record preview approval or A/B selection. Use HTML without dependencies on external files via relative paths.

## AI documents (`docs/asterbraid/`)
Documents agents leave while developing are committed under repository `docs/asterbraid/`. Persist across sessions; implementer reads in own worktree via `sched sync`.
| Folder | Writer | Contents |
|---|---|---|
| `requirements/` | manager | Requirement analysis: source, stated → tasks, inference/evidence, unresolved → decisions. Reference original documents (original is authoritative); requirements agreed in conversation are original here, show and confirm |
| `research/` | researcher | Research/diagnosis. For existing project, also leave **project map** after setup (`…-MAP.md`, within 60 lines: modules/responsibilities, entry/test methods, contract locations, conventions). Agents use map to choose files, judge by code. Edit only after integration changing structure. Same task leaves **code conventions** (`…-CONVENTIONS.md`, within 40 lines: framework/libraries, formatter/linter settings, example file:line for naming/comments/error handling/testing) and include in design/implementation/verification instructions |
| `design/` | architect | Design/contracts. Implementer follows and verifier checks |
| `reports/` | manager | Final report (results, decisions, remaining risks, user actions) |

File name `YYYY-MM-DD-HHMM-<task ID or topic>.md`; creation time/author/source/related task and decision at top. Subagents write only; manager commits immediately as `docs(asterbraid): …`.
At top of requirements docs put `Status: In progress | Partially complete (remaining) | Implemented — integration commit` and feature table; in `docs/asterbraid/INDEX.md` top Remaining Work table (follow-up candidates, user actions, next decisions, source) and document list/status (manager updates on final/intermediate handoff). One table for remaining work.
Do not delete old docs. If superseded, put `Superseded: <new file>` at top so agents do not treat old contract as current.
If only docs change, do not run tests (`docs/` in `ignored_prefixes` of `verify.config.json`). Preview HTML and state/decision/verification records remain in `.git/claude-auto/` and `sched` (approve by hash and program checks).
When giving requirements in conversation, say "Organize what we discussed as requirements, show me, and proceed after confirmation."

## Design depth
Manager decides per task, independent of risk (verification count).
| Depth | When used | Required in design.md |
|---|---|---|
| light | Small changes with clear scope | Files/interfaces to change, impact scope, boundary/error conditions, testing method |
| standard | Normal features, multiple modules, shared contracts | + alternatives, module responsibility/dependency direction, public interface contract (input/output/errors), data model, assigned paths per task |
| deep | Core structure, complex algorithm, data integrity/security (deep profile automatic) | + transitions, concurrency, failure/recovery, security, nonfunctional goals, migration (`references/deep-checklist.md`) |

Standard/deep designs include **acceptance test list** (input → expected result per requirement) and implementer converts to tests.
**Design review**: deep design must PASS with another reviewer (verifier) before implementation assigned (`sched next --pool review` → `design-review`). If FAIL, redesign.
Disable (off) or have manager ask each time as decision (ask) in Commands or `/asterbraid review off|deep|ask`.
Implementer reports changes to manager rather than silently changing design contract; verifier checks adherence.
Verifier lists all blocking defects each round (avoid exhausting retry limit by finding one each round).

## Optional skills
Use if available, otherwise follow same principles. User installs. Do not follow separate worktree/subagent/merge procedures from skills (overlap scheduler).
| Skill | Agent | Use |
|---|---|---|
| test-driven-development, systematic-debugging, verification-before-completion (superpowers) | implementer | New behavior, failure with unknown cause, before completion report |
| playwright-cli | verifier, designer, researcher | verifier: open actual web UI, compare preview and check buttons/inputs/console errors (if absent, note "Browser verification not performed" and judge from other evidence). designer: check browser renders preview. researcher: open actual page when search result insufficient |

## Design skills (optional)
Designer chooses only those in session via `Skill`. If absent, use basic procedure. User installs.
| Skill | Use | Source/license |
|---|---|---|
| frontend-design | Screen prototype | anthropics/claude-plugins-official (Apache-2.0) |
| ui-ux-pro-max | Design system/tokens/accessibility | nextlevelbuilder/ui-ux-pro-max-skill (MIT) |
| visual-explainer | Diagram/flowchart/ERD/alternative comparison | nicobailon/visual-explainer (MIT) |
| impeccable | Design quality review (verifier too) | pbakaus/impeccable (Apache-2.0) |
Do not use external CDN/fonts/installations recommended by skills, per `preview-workflow` rules.

## Settings
Scheduler settings (`auto.config.json`: slots, profiles, retries, protected branches) same as "Settings" in `autonomous-parallel-dev` README.
Change Mod settings through Claude Code settings menu (or `pluginConfigs` in settings).
| Key | Default | Meaning |
|---|---|---|
| `openOnStart` | true | Open Pane on start (if narrow, wait until wider) |
| `layout` | auto | auto / mini / compact / wide |
| `paneColumns` | 90 | Width requested when docking |
| `refreshSeconds` | 1 | Snapshot file change-check interval (read only when changed) |
| `allowActions` | true | Read-only if off |
| `toolDetail` | names | names: tool/file names only / masked: show start of command masked |
| `launcher` | uv | sched.py execution method (uv / python / python3 / py) |
| `maxEvents` | 300 | Observed events retained in memory |
| `statusLine`, `notify` | true | Status line, toasts |
| `stallMinutes` | 10 | Stall warning if no tool calls for this duration |
| `tellManager` | false | If on, append new warnings once as manager-readable notes |
| `palette` | theme | theme: terminal colors / night: night sky (also in Commands/`/asterbraid palette`) |
| `uiLanguage` | ko | ko: Korean / en: English (also in Commands; stored choice takes precedence) |
View selections (tabs/filters/layout/colors) are session state, survive reload and default in new session. Display language is saved separately across sessions.

## Security
- Mod returns `next(e)` results unchanged from observation Hooks (`agent.spawn`, `agent.report`, `tool.call`). Does not change permission decisions/tool inputs/prompts.
- Processes only executed through argv: `git rev-parse`, project `.claude/hooks/sched.py` (check actual path within repo), browser opening. User input enters as one argument.
- State changes only on user clicks or input. Rendering/event alone never executes approval/cancellation/recovery/merge. `recover`/`cleanup`/integration absent from Mod.
- Preview opens only registered files inside `previews/`. Tool summaries/logs mask secret patterns. Nothing sent externally. Calls no model.
- Permission rules are command-string comparisons, not sandbox. Mod runs separately from Bash permissions, so modifying Mod source (`.claude/skills/`) requires approval.
- Direct `git merge`/`git worktree remove` do not ask. If agents violate instructions and directly merge into integration branch, unverified merges may enter.
  Manager/implementer instructions prevent it (merge via `integrate.py`, conflicts via `sched sync`). To ask again for one session:
  `claude --agent manager --settings '{"permissions":{"ask":["Bash(git merge *)"]}}'`.

## Performance
- Write snapshot once under same lock when writing state (one additional git call). Mod only checks file timestamp and reads if changed, no scheduler lock.
- Accumulate tool call observations in memory; write once per refresh period. Rendering reads state only, no files/processes touched.

## Recovery and multiple sessions
- When Mod restarts, reads snapshot and restores display. Does not change task state because session events disappeared.
- Agent observation is per session. Tasks running in another session display "Execution unconfirmed". Manager judges recovery with `sched recover`.
- Even in linked worktree, reads same state in common git folder.

## Local finalization (`finalize.py`)
Explicit helper for user to fast-forward verified and merged results on integration branch (`integration`) into local target (e.g. `main`).
Per harness rules, no remote push, not automatically executed, user runs directly.

```
python .claude/hooks/finalize.py --target main           # preview only (no ref changes)
python .claude/hooks/finalize.py --target main --apply   # local fast-forward with user approval (--yes also supported)
```

- **Safety checks**:
  - Verify recorded integration branch and clean checkout (`git status --porcelain`)
  - All registered tasks must be `COMPLETED` or `CANCELLED` (refuse if in-progress/incomplete/`BLOCKED` remain)
  - Verify independent verifier pass evidence for completed tasks and full integration branch tests (`verify.py`) pass
  - Verify target branch exists and is ancestor of integration branch (refuse diverged branch)
  - Check target branch not checked out in other worktree
- **Application method**:
  - Only `git merge --ff-only`; never perform `force`, `reset --hard`, `git push`.
  - Restore original branch automatically on execution failure, detect and stop on races changing commit SHA during testing.

## Tests
- Scheduler: `python -m unittest discover -s tests -p "test_asterbraid.py"` (rerun existing autonomous tests on this template for regression + extensions)
- Mod: `claude plugin validate .claude/skills/asterbraid-dashboard`, `claude plugin test .claude/skills/asterbraid-dashboard`
- Types: after loading Mod folder once, engine writes `.claude-plugin/types/`, then `npx -p typescript tsc -p .claude/skills/asterbraid-dashboard`

## Limitations
- Actual Claude Code session tests (one example project, new install/migration of existing project/update/overnight away) repeated, issues reproduced in tests and fixed.
  Still one example. Scheduler also tested in actual git repos, Mod with engine tool (`claude plugin test`) and type checking.
- Mods API early access. This Mod is based on Claude Code 2.1.331; on version change recheck starting with `claude plugin validate`.
- Agent ↔ task link depends on manager placing marker on first instruction line (instruction). Without it, shown only as "Unlinked".
- Per-agent cost unknown. Tokens are Claude Code reported values (latest request input + output), session cost estimated.
- Whether user actually answered depends on manager following instructions when recording (`--by user`). Pane clicks recorded `--by tui`.
  `sched.py` execution allowed by permission rules, so program cannot prevent agents violating instructions and calling `approve`/`decide answer` directly.
- Warnings based on numbers, do not explain cause. Long-stage warning only if ≥3 past records for same state.
- Project `.claude/skills/` plugins load only from repo root after folder trust. Organization policy may block.
- Other limitations (parallel execution depends on manager instructions, permission rules not sandbox, full tests every integration) same as `autonomous-parallel-dev`.

## Suitable and unsuitable projects
- Suitable: many long-running tasks, user watches progress and frequently needs UI/design decisions.
- Unsuitable: environments without Mods (→ `autonomous-parallel-dev`), a few small tasks (→ `solo-guarded-dev`), projects without tests or with slow tests.

## Subagent model settings

Use Model tab 9 or `/asterbraid models` to choose economy/balanced/performance/restore defaults and individual role models. Selected values preview immediately; files only modified when clicking Apply model settings. Apply result shown at top and all MD files reread for confirmation. Python `.claude/hooks/model_config.py` modifies and saves only YAML `model` field in `.claude/agents/*.md`. Mod reads files; spawn Hook only observes execution model, does not override. Applies to new runs after Claude Code reflects agent file update. Running/resumed agents not changed. Architect individually selectable (Fable preset default). Implementer and Verifier may choose/apply same model alias. Only shows notice that same model may reduce verification diversity; roles/procedures remain separate. Original defaults Opus/Sonnet/Fable/Sonnet/Sonnet/Haiku (implement/verify/design/research/designer/Explore); manager does not specify model arg even for low risk. Uses read-only `asterbraid-explore.md` instead of built-in Explore. Manager model changed via Claude Code `/model`. Displayed execution model is Claude Code reported value, does not guarantee actual model or cost behind OmniRoute. Does not change effort or custom model IDs.

Agent tab (3) also shows Claude Code reported model beside role. Full name at wide, abbreviations HAI/SON/OPU/FAB when narrow. Requested-only observations marked `~`, existing unconfirmed records `?`. At normal width preserve phase names and teammate waiting status; omit last tool/tokens/tool count in that order if insufficient space.

### Git management of model files (existing install migration)

Track agent MDs in Git. Install/update removes six exact ignore rules added by former installer, preserves other project ignore rules. In projects already untracked, after update add agent files and changed .gitignore again on integration branch in main checkout and commit.

```sh
git add -- .gitignore .claude/agents/implementer.md .claude/agents/verifier.md .claude/agents/architect.md .claude/agents/researcher.md .claude/agents/designer.md .claude/agents/asterbraid-explore.md
git commit -m "chore: track AsterBraid agent definitions"
```

Model application remains a normal Git change to actual MDs. No automatic add/commit, skip-worktree or assume-unchanged. Existing clean-worktree checks for integration/finalization unchanged, so user review and commit required before integrating after model change. New clones/worktrees receive committed agent definitions. Installer update preserves selected model if only model changed; other prompt edits follow existing conflict policy. If custom ignore rules hide agent files, check with git check-ignore -v and manually adjust the rule.
