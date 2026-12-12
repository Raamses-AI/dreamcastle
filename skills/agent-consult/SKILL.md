---
name: agent-consult
description: Read-only query of the dreamcastle memory store — recall topics, read memory files, and answer with provenance and confidence intact. Use before starting work related to past sessions, when the user asks "what do we know about X", or when you need historical context without writing anything.
---

# agent.consult

Read-only. Consulting never writes memories.

1. `dreamcastle recall <query>` — find matching memories (file:line + heading).
2. Read the full memory file for context. Respect each memory's confidence
   tag when relying on it:
   - `verified` — strongest; still run `dreamcastle verify` if it references
     paths that may have moved.
   - `asserted` — stated but never confirmed; say so when you rely on it.
   - `uncertain` — a hypothesis, not a fact.
3. Answer **citing provenance**: which memory, which source session, which
   confidence level.
4. If nothing matches: say *"the castle has no memory of this"* — never fill
   the gap from imagination.
