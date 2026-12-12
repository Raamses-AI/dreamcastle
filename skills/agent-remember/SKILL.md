---
name: agent-remember
description: Write durable memories into the dreamcastle store with mandatory provenance and honest confidence tags. Use when consolidating lessons from a session, recording decisions, gotchas, preferences, or failure post-mortems, or when the user asks you to "remember" something for future sessions.
---

# agent.remember

Memories are the castle's load-bearing walls. A bad memory becomes a future
hallucination. These rules are non-negotiable.

## Before writing

1. `dreamcastle recall <topic>` — if the topic exists, **merge** into it (edit
   the memory file); never stack near-duplicates or contradictions.
2. Trace to source material: a digest, tool output, or a file you read.
   **Never derive a memory from another memory.**

## Write

```bash
dreamcastle remember \
  --topic "<topic-slug>" \
  --confidence <verified|asserted|uncertain> \
  --source <session-id-or-path> \
  --text "<standalone memory>"
```

- `verified` — you observed it (tool output, file contents, a command that ran).
- `asserted` — the user or model stated it; you did not independently confirm.
- `uncertain` — your inference. Honest uncertainty beats laundered falsehoods.
- **Standalone**: no "as mentioned above", no unbound pronouns. A future agent
  with zero context must understand it.
- **Failures are first-class**: "tried X, fails because Y" stops future-you
  from repeating dead ends — the biggest accuracy win there is.

## After writing

- If the new memory supersedes an older one, **edit the older one in place**.
  Merge, don't stack.
- When unsure: mark `uncertain` or omit entirely. Gaps in memory are fine;
  false memories are not.
