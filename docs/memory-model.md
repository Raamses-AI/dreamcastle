# Memory model

The castle's memory is deliberately boring: **markdown files, one per topic,
one `##` section per memory.** Boring is a feature — any agent can read,
merge, and fix it without special tooling, and git can version it.

## File format

```markdown
# <topic>

<intro: what this topic covers. optional, one or two lines.>

## <ISO-8601 timestamp> | <confidence> | src: <session-ref>
<Memory body.

Standalone: no "as mentioned above", no unbound pronouns.
A future agent with zero context must understand it.>

## <later timestamp> | uncertain | src: /path/to/session.jsonl
<Refined or contradicting memory. When this supersedes an older one,
EDIT the older one in place (merge) rather than stacking contradictions.>
```

### Fields

| Field | Values | Meaning |
|---|---|---|
| timestamp | ISO 8601 UTC | when the memory was written (dream time) |
| confidence | `verified` / `asserted` / `uncertain` | see below |
| src | session id or path (future: `entry:<id>` for entry-level provenance) | where the source material lives |

### Confidence semantics

- **`verified`** — observed directly: tool output, file contents, a command
  that ran and its result. The strongest kind; still subject to staleness
  (`verify` exists for that).
- **`asserted`** — stated by the user or a model, not independently confirmed.
  True enough to act on, flagged so future-you knows it was never checked.
- **`uncertain`** — inference, hunch, "probably". Honest uncertainty is a
  feature: it prevents false memories from entering the castle wearing
  confidence clothes.

## Lifecycle

```
born (remember) ──► living (recalled, re-verified) ──► fading (aged, unrecalled)
                        │                                   │
                        ◄── revived (merged into new)       ▼
                                                      archived / deleted
```

- **born**: written during a dream, with provenance.
- **living**: `recall` hits keep memories relevant; `verify` keeps references
  honest.
- **fading** (planned, v0.3): memories track last-recall; unrecalled ones age
  and get flagged for re-verification or archive — a forgetting curve, because
  a castle that remembers everything remembers nothing well.
- **merged**: the normal end state. New information refines old memories in
  place; contradictions are resolved, not stacked.

## Rules (enforced by convention, checked by review)

1. Provenance mandatory — no `src:` means the memory doesn't belong.
2. Never derive a memory from another memory; trace to source material.
3. Merge over append; edit superseded memories in place.
4. Standalone writing — zero-context readable.
5. Failures are first-class memories ("tried X, fails because Y").
6. Gaps are fine; false memories are not. When unsure: `uncertain` or omit.

## Example

See `examples/memories/project-gotchas.md` for a realistic topic file, and
`examples/dream-log.md` for what a dream journal entry looks like (planned
v0.2 output, written by hand for now).
