# asterbraid-dashboard

Control Mod for `asterbraid` (Claude Code plugin, hooks module). Usage, commands, settings, security and limitations are in the template [README](../../../README.md) and [DESIGN](../../../DESIGN.md).

| File | Role |
|---|---|
| `hooks/register.tsx` | Observe events (without changing results), read snapshots, `/asterbraid`, render Pane, send only user actions to `sched.py` |
| `hooks/core.ts` | Pure functions: snapshot validation, marker, command parsing, sched arguments, character widths, panel lines, warning detection |
| `types/index.d.ts` | `$.state` contract and snapshot types (sched.py `SNAPSHOT_SCHEMA` 1) |
| `tests/dashboard.test.tsx` | `claude plugin test` (overall dashboard) |
| `tests/selectors.test.tsx` | `claude plugin test` (color and decision-mode selectors) |

Check: `claude plugin validate .`, `claude plugin test .`, (after one load) `npx -p typescript tsc -p .`. Based on Claude Code 2.1.331.
