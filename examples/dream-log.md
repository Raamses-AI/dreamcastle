# Dream log — 2026-12-11 (example)

_Example of what a v0.2 dream journal entry will look like. Written by the
dreaming agent at the end of each dream. Dreams are auditable: future agents
can read these to learn what past dreams kept, merged, and discarded — and
why._

## Session dreamed

- `01a26724` (cwd `/home/sean`, 2026-12-10, 24 messages, ~8k tokens)

## Kept (3)

1. `project-gotchas` ← CUDA 12.4 requirement (verified — saw the linker error
   and the fix that worked)
2. `project-gotchas` ← numpy 2.x dead end (verified — import traceback + pin)
3. `user-prefs` ← terse commit messages (asserted — user said it, never saw it
   in a config; tagged accordingly)

## Merged (1)

- Folded "postgres on 5433 for integration tests" into `project-gotchas` as
  `uncertain` — it was already half-recorded there from the 12-09 dream; this
  session added the connection-refused detail.

## Discarded (and why)

- 14 tool results of `ls`/`cat` output — transient exploration, nothing
  durable in them.
- A failed approach (editing the wrong file, then reverting) — no lesson
  beyond "read before editing", which is already covered by an existing
  memory in `workflow-rules`.
- Greetings, status chit-chat, and two near-duplicate user messages.

## Trimmed

- Appended 6 `context_edit` entries dropping tool results >1200 chars older
  than the last 10 (mostly build logs already summarized in memory).

## Verification

- `dreamcastle verify`: 2 path references checked, 0 stale.
- One memory (`postgres on 5433`) flagged `uncertain` — left as-is rather
  than guessing.

## Notes for future dreams

- The `workflow-rules` topic is getting long; consider splitting into
  `workflow-rules` and `testing-habits` at the next deep dream (REM-style
  reorganization).
