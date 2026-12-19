# Design records — AsterBraid

The decisions of `autonomous-parallel-dev` remain unchanged (JSON state + locks, `.git/claude-auto/`, state changes only via `sched.py`, programmatic integration, temporary integration worktree, evidence tied to commits). The following are additions in this template.

## Research (2026-11-24)
| Subject | Version | Confirmed |
|---|---|---|
| Claude Code | 2.1.331 | Mods API types (`claude-code.d.ts`), `claude plugin validate` / `test`, plugin-authoring skill |
| Official plugins/loading docs | Read 2026-11-24 | Project `.claude/skills/<name>/` plugins automatically load as `<name>@skills-dir`, require trust approval and repository root, do not read `.claude/plugins/` |
| scasella/claude-flightdeck | `626cc0b` (MIT) | Manifest `userConfig`, separation of `register.tsx`/`core.ts`, tracking `agent.spawn`/`turn.complete`, layout selection, `.catch` fallback rendering, CI (validate/test/tsc). **Referenced structure only, did not copy code** |
| Design skills | claude-plugins-official `5cec671`, ui-ux-pro-max `f2f7266`, visual-explainer `9d5f880`, impeccable `b49177d` | Skill name varies by installation method (`plugin:skill` / `skill`). MIT/Apache-2.0 licenses. Not included in repo |

## Decisions
| Topic | Decision | Reason |
|---|---|---|
| Name (2026-11-25) | Unify human-facing name as **AsterBraid**: Mod `asterbraid-dashboard`, command `/asterbraid`, skill `asterbraid-bootstrap`, documents `docs/asterbraid/`, template folder `asterbraid/` (flagship template, exempted from the `method-dev` naming convention, formerly autonomous-mods-dev). Engine internal names (`.git/claude-auto/`, `auto.config.json`, `[auto-task]`, snapshot `schema`) unchanged | harness/autonomous/auto were mixed. Avoided Loom/Heddle because many open-source projects in the same field might conflict with commands (search 2026-11-25). Internal names share the autonomous-parallel-dev engine; changing them breaks in-progress projects |
| Separate template | Copy `autonomous-parallel-dev` and extend only this template | Do not change existing engine; confine dependency on Mods API (early access) to this template |
| Mod location | `.claude/skills/asterbraid-dashboard/` + `enabledPlugins` | Only location automatically loaded from projects. No `--plugin-dir` or user settings changes needed |
| State source | One `state.json` from `sched.py`. Mod has no separate DB/scheduler | Implementing rules twice causes divergence |
| What Mod reads | `dashboard.json` (schema_version 1), written under the same lock when state is written | Mod takes no lock and launches no subprocess each tick. Reads only when file timestamp changes |
| Snapshot failure | State write still succeeds; leaves `dashboard.error.json`. Mod marks stale | Screen problems must not stop development |
| What Mod writes | Only user-clicked/entered approvals, revision requests, decisions, slots, pause and priority through `sched.py` argv | Same checks apply. No shell; input goes in as one argument |
| Agent ↔ task | Put marker returned by `start` on first instruction line; Mod trusts only that | Guessing from role names/descriptions cannot distinguish multiple same-role agents or rework |
| Slots vs execution | Count scheduler occupancy and observed runs separately, show difference as "Execution unconfirmed" | Assignment does not mean running (session disconnected, another session) |
| User decisions | `decide add/answer/cancel`. Only tasks tied to open decisions refuse `start`/`integrate`. Response once | Distinguish BLOCKED (failure) from awaiting decision. Independent tasks continue |
| Preview approval | Approve what was seen with `--version`/`--sha`; recheck disk file hash and record criteria hash in approval | Old approval cannot apply to a new version; do not approve files changed after registration |
| Dashboard | Screen source `.claude/previewUI/preview.html` + injected data JSON. Generated `previews/index.html` unchanged | Separate Python string HTML for editing. Escape `<` and render only via `textContent` |
| Dashboard approval buttons | None. No local server either | Static HTML buttons cannot change state; server is an attack surface. Approval via Pane/CLI/manager |
| Preview isolation | `sandbox="allow-scripts"` iframe | Preview code cannot reach parent page/approval flow |
| Designer skills | Preload only `preview-workflow`; invoke design skills with `Skill` when available | Works without external skills. Names vary by installation so preloading breaks |
| Initial setup | (Procedure in `asterbraid-bootstrap` skill, load once to keep manager prompt light) With only template + design docs, manager fills `CLAUDE.md` TODOs, `verify.config.json`, `.gitignore`, confirms, commits, creates `integration`, runs `sched init` | Removes manual steps people must remember. Test commands/review criteria come from design docs, so manager reading them can fill accurately. User sees test-setting edits once through approval prompt |
| Install/update (2026-11-25) | User runs `asterbraid.py install`, `update`, `check`. Copy harness files and record hashes; settings.json only additive at JSON level; append one `@.claude/asterbraid.md` line to existing CLAUDE.md. Separate harness rules in `.claude/asterbraid.md` | e2e4: manager was blocked twice by permission classifier while merging settings.json in migration, then finished without Hooks/push denial (agent editing its own permissions). User-run program is not blocked, preserves user edits by hashes and can apply new template versions |
| Away (2026-11-25) | `sched away [--previews]`/`back`. Only while away, adopt recommended ui/ux/direction/architecture/requirements decisions with `decide adopt` (by away); with `--previews`, latest preview `approve --by away`. On return use `away-review` to keep/reconsider | User delegates overnight. Predetermined delegation scope keeps rules same as when awake instead of a deadline; dependency/breaking/environment/data are still decided by user |
| Direct git permissions | Allow `git merge`/`git worktree remove`; rebase, `reset --hard`, `branch -D`, `remote` require approval | Approval requests stopped automatic loop in actual use (user experience). Program-mediated merge is unrelated to original rules; ban direct merges in instructions |
| Pause | Refuse only new `start`. Running agents, verification and integration continue | Scheduler has no API to forcibly stop agents and does not discard half-finished tasks |
| Anomaly detection | Long stages by `sched.py` (3× past median, 10 minutes, 3 samples); stalls/repeated failures/ghost slots by Mod. Warn only | Cheaper and reproducible compared to resident LLM supervisor. Only manager judges cause |
| Warnings to manager | Screen/toast by default; append as note only when `tellManager` enabled | Do not intervene in conversation context without user's knowledge |
| Model calls | Mod makes none | Cost and nondeterminism. Manager records explanation via `sched note` |
| View state | `$.state` (session). Survives reload, defaults in a new session | Tabs/filters are personal view state. Development rules only in `auto.config.json` |
| Design necessity (2026-11-25) | Per-task `design_depth` (light/standard/deep, `--needs-design`), independent from profile/risk (verification count). Deep profile automatically deep | Even low-risk tasks need design when sharing contracts. In both e2e runs UI relied on CORE contract without dependency |
| Design format | `architecture-design` skill (preloaded only by architect). Deep checklist separated into `references/` | Required items per depth prevent implementer guessing. Read long checklist only for deep to save context |
| Agent models (2026-11-25) | manager/implementer opus, architect fable, others sonnet | `inherit` makes implementer model depend on session launch, so fixed opus (same quality as e2e so far). Architect runs fewer times with concentrated difficult reasoning, where fable at 2× price has greatest effect. Manager repeats short judgments over long periods so fable's long answers/cost are unfavorable |
| External methodology skills | Only advise implementer to use superpowers TDD/debugging/completion verification "if available". Not required/preloaded | Availability/names vary by environment. Do not use their separate worktree/subagent/merge procedures as they overlap scheduler |
| AI document location (2026-11-25) | Write in `docs/asterbraid/{requirements,research,design,reports}/` with date/time names and manager commits immediately | In e2e3 contract documents were only in notes under `.git` or main checkout, invisible in worktrees and absent from integration. Conversational requirements did not persist. Preview/state/evidence remain due to hash/program checks |
| Dependency change | `sched deps` (before implementation, cycle check), `cancel` of approved preview task requires `--force` | e2e3: cancelling/re-registering to change dependency broke preview approval link |
| Research-only task | `sched done --close` (notes required, refuses if branch exists) | First e2e had no way to close diagnosis tasks; accumulated as BLOCKED |
| Cleanup preview | `sched cleanup --dry-run` | Auto-mode classifier refused cleanup with invisible targets (second e2e). Showing list first lets user/classifier judge |
| Verifier assignment (2026-11-26) | Assign required number to submitted commit using `start ID --pool verify --agent V`, count only evidence from assigned names (`verify_assignment`) | e2e5: one verifier left evidence under three names, could fulfill "2 verifiers" alone; three verifiers appeared for same task |
| Merge-only blocking decisions (2026-11-26) | `decide add --hold merge` (start/verify, wait only for merge), `--ask-user` (refuse adopt while away) | e2e5: one data decision stopped even implementation overnight. Do what can be done with temporary data and wait only to apply. User-reserved storage choice was classified architecture and automatically adopted |
| Design review (2026-11-26) | Deep design: `next --pool review` → implementation only after verifier PASS in `design-review`. `review-mode off|deep|ask` (saved in state, switch in Mod). Skipping requires answered decision | Wrong design in large tasks means redo entire implementation. Add one review stage instead of resident deputy manager |
| Notes folder location (2026-11-26) | `.asterbraid-tmp/<ID>` inside calling checkout (ignored via `.git/info/exclude`) | e2e5: `.git/claude-auto/notes/` was outside worktree so isolated implementer's Write was refused, task stopped, and manager escalated as user decision (environment) |
| Assignment only from main checkout | Refuse `sched start` from worktree | e2e5: implementer directly ran `start` on RETRY resume, leaving worktree ID as agent name |
| Waiting (2026-11-26) | Manager ends turn if no work. All `next` output includes `attention` (RETRY/open decision). Mod header shows stuck reason | e2e5: manager called `next --pool merge` 491 times within one turn over 96 minutes, missed FAIL report that arrived only after turn ended for 65 minutes (64% of manager cache reads). Resident monitoring agent has same structure, does not help and costs tokens |
| Occasional procedures | `asterbraid-procedures` skill (blockers/intermediate handoff/final). manager.md within original size | Instructions consume tokens each launch. Tests (`TestAgentRules`) ensure core rules are not omitted |
| git time limits | sched git call 100 seconds, refresh lock time for each git call while holding lock (both autonomous templates) | If git stalls while lock held, another process removes lock after 120s and writes concurrently (external review). Do not use `os.kill(pid, 0)` for PID liveness on Windows as it terminates process |
| Installation backups (2026-11-26) | Original files before changes in `.claude/asterbraid.backup/<time>/`; restore on failure and provide `rollback` (last 3) | Mixed new instructions and old sched.py after partial failure behave strangely. Let users unfamiliar with harness restore |
| Research/design deliverables (e2e6) | `start --pool research|design` provides definite path `output`. Researcher/architect instruction says "requested deliverable and input to next tool". If only report arrives, manager copies original and closes (not bypass) | e2e6: Claude Code appended "do not write report/findings .md" to subagent instruction, overriding rule; diagnosis docs missing, `done --close` refused and 3 diagnosis tasks accumulated blocked. Do not force programmatically (no new path such as `--from-stdin`); define path and fallback procedure |
| Old worktrees on cleanup (e2e6) | Cleanup finds and removes old worktrees checking out old branches, handles failures per task. Also removes `.asterbraid-tmp/<ID>` in main checkout (both autonomous templates) | e2e6: `branch -d` failed due to old worktree, entire command stopped, already removed tasks remained `cleaned=false` |
| Engine version (e2e6) | Record writer sched's `engine` in state file; old sched refuses state written by newer engine (advise `sched sync`). Update advises harness commit | e2e6: in-progress worktrees still had old sched after update and could modify new state. Enforced from this version (already installed old sched lacks check) |
| Convention document reminder (e2e6) | If MAP exists but CONVENTIONS does not, notify through `attention` in `next` | e2e6: for projects with map created before conventions feature, every instruction still had `conventions=null` after update |
| Screen rules/colors (after e2e6) | Three text levels: headings (separator), body, description. Do not truncate table IDs. Colors in one core table. Palettes (after e2e7): theme, night, campfire, forest, rose, charcoal, paper; distinct background hues; body ≥7:1, dim/state colors ≥4.5:1, five state colors spaced ΔE ≥20 (tests). Dracula/Nord/Catppuccin/Slate with all navy backgrounds and dim text 2.4–3.8:1 removed and read as night. Read design/research docs and design review results in task tab only | Terminal has one font size, so varying bold/dim/separator across tabs looked like different sizes. Document viewing limited to .md inside `docs/asterbraid/` (check actual path) |

## Update criteria after e2e7 (2026-11-26)
- Organize decision delegation into explicit user choices `Direct confirmation / Away / Delegate all decisions`. Delegate all authorizes manager decisions regardless of kind, but does not remove tool permission refusals, push bans, credential access bans, etc. Distinguish source of user answer and delegated choice.
- Decision selector in commands tab includes description, current applied value, selected value and apply button. Pausing new assignments and terminal auto mode for tool permissions are different features.
- Summarize lists but allow full contents in expanded details. Display branch/worktree when their paths are recorded; put blocked below ready/waiting.
- Do not conclude isolated agents ended just because absent from run list. Reflect stage completion confirmed by scheduler verdicts and observed events; distinguish ended history from current running count.
- Clone e2e8 independently from e2e7 integration commit. Do not bring unmerged branches, old worktree links or old state files into new test as completed results.

## Shared code policy
| File | Policy |
|---|---|
| `verify.py` | Same file across all templates (tests check) |
| `sched.py` | Superset of `autonomous-parallel-dev`. Keep existing commands/output, only extend. Rerun existing autonomous tests on this template (only disable new gates: verifier assignment/design review). On 2026-11-26 split internals into `sched_store` (storage/locks/git), `sched_rules` (state rules), `sched_view` (metrics/snapshot). Names still visible in `sched` (no integrate.py/test changes); only moved function bodies |
| `integrate.py` | Differs in just two places: refuse pending decisions (including `hold merge`), refresh snapshot after recording integration (AsterBraid-added comment) |
| Engine bug fixes | Apply to both autonomous templates and verify with each one's tests |

## What is ensured and how
| Item | Method |
|---|---|
| Refuse start/integration of tasks pending decision, duplicate response/nonexistent option | Program + tests |
| Refuse new assignment while paused, retain running tasks | Program + tests |
| Refuse preview version/hash mismatch, changed file after registration, old-version revision request | Program + tests |
| Snapshot update, retain state write on failure, wait reasons, long-stage warning | Program + tests |
| Prevent `</script>` escape in dashboard data, separate screen source | Program + tests, render checked in actual browser (Edge headless) |
| Mod: marker link, approval argv/hash, read-only, refuse previews outside folder, render alone does not write, show corrupted snapshot, warning judgment | Engine test tool (`claude plugin test`) + type checking |
| Manager uses marker/decision/note per instructions and copies user answers accurately | Instructions |
| Pane placement, auto open, active indication in `/plugin`, browser opening | Checked in actual session e2e. `tellManager` notes and actual night palette display unconfirmed |

## Excluded
- Approval buttons in HTML dashboard and local approval server; Mod executing recovery/cleanup/integration or forced agent termination.
- Auto parallelism adjustment, per-agent cost (API does not provide it), model-generated summaries.
- Separate JSON Schema file (contract is `types/index.d.ts` and `SNAPSHOT_SCHEMA` version check).
