---
name: agent-dream
description: Consolidate a finished AI session into durable castle memories — extract the digest, reason over it, remember keepers, merge duplicates, trim stale context, and log the dream. Use during idle time, after finishing a work burst, or when asked to "dream", "consolidate memory", or clean up session history.
---

# agent.dream

Deep sleep for an agent session. The CLI prepares; **you** do the thinking.
Full manual: `AGENTS.md` in the dreamcastle repo. **Never dream a live
session** (one you are currently running in, or one modified in the last
minutes).

## The loop

1. `dreamcastle scan` (or `dreamcastle next`) — pick a finished,
   not-yet-dreamed session.
2. `dreamcastle extract <session>` — then **read the digest file** it prints.
3. Consolidate from the digest:
   - **Keepers**: decisions and their reasons, user preferences, environment
     gotchas, verified outcomes, failure lessons.
   - **Discard**: transient state, dead ends without lessons, huge tool
     outputs, chit-chat, anything already captured.
   - For each keeper, follow the **agent-remember** skill (provenance and
     confidence are mandatory).
4. Optional: `dreamcastle trim <session>` (dry run), then `--apply` if the
   candidates look right. Trims are append-only `context_edit` entries;
   history is never rewritten.
5. `dreamcastle mark-dreamed <session> --note "<kept/merged/discarded summary>"`
6. Periodically: `dreamcastle verify` — fix any stale references it flags.

## Rules

- Never write a memory from another memory; trace to source material.
- Merge over append; edit superseded memories in place.
- When unsure: mark `uncertain` or omit. Gaps are fine; false memories are not.
- One dream at a time per session; if other agents share the castle, check
  `dreamcastle status` first.
