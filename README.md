# dreamcastle

> **Dreams for agents.**
> Humans consolidate memory during sleep: important experiences are promoted to
> long-term memory, noise is discarded, stale connections are trimmed. Agents
> never do this — their context just rots, and confident-sounding rot is how
> hallucinations happen.
>
> **dreamcastle gives agents a sleep cycle.** During downtime, an agent picks a
> period, re-reads its own sessions, consolidates what matters into durable
> memories with provenance, discards noise, and trims stale context — safely,
> append-only, locally.

`v0.2.1` — early. Single-file Python CLI, zero dependencies.

---

## What it does

An agent (any agent that can read a file and run a command) sets itself up from
[`AGENTS.md`](AGENTS.md), picks a downtime window, and runs the **dream loop**:

```
scan ──► extract ──► consolidate ──► trim ──► mark-dreamed
  │         │             │            │            │
  │         │             │            │            └─ log the dream
  │         │             │            └─ append-only context edits
  │         │             └─ the agent's own thinking: keepers, mergers,
  │                discards → `remember` with provenance + confidence
  └─────────┴─ digests: transcript, tool stats, files touched, compactions
```

The CLI prepares digests and applies decisions. **The agent does the thinking.**
That division is deliberate: consolidation is a reasoning task, and the agent
is the reasoner.

### Anti-hallucination by design

- **Provenance is mandatory** — every memory records the session it came from.
- **Confidence tags** — `verified` (observed) / `asserted` (stated, unconfirmed)
  / `uncertain` (inference). Honest uncertainty beats laundered falsehoods.
- **No memory-from-memory** — memories must trace back to source material.
- **Merge, don't stack** — contradicting duplicates are purged on merge.
- **Failures are kept** — "tried X, failed because Y" is the highest-value
  memory class; it stops future-you from repeating dead ends.
- **`verify`** — periodically re-checks every path and source reference in the
  castle for staleness.

### Safety guarantees

- **Append-only.** Session trimming never rewrites or deletes history; it
  appends `context_edit` entries (pi format) that the harness honors when
  rebuilding context. Delete the edits, get the original context back.
- **No destructive defaults.** Trims are dry-run unless `--apply`.
- **Live-session guard.** Dreaming a session you're currently in is warned
  against, never forced.
- **Local-first.** The castle is plain files under `~/.dreamcastle`. Nothing is
  uploaded.

## Quickstart

```bash
git clone <this repo> && cd dreamcastle
chmod +x dreamcastle
./dreamcastle init                 # creates ~/.dreamcastle (the castle)
./dreamcastle scan                 # what sessions exist? which are dreamed?
./dreamcastle next                 # or just ask: what should I do next?
```

Then hand the repo's [`AGENTS.md`](AGENTS.md) to your agent and let it dream.
Or run the loop yourself — see the [dream loop](AGENTS.md#3-the-dream-loop)
in the agent manual.

Optional: `ln -s "$PWD/dreamcastle" ~/.local/bin/dreamcastle`

## The sleep cycle (roadmap concept)

Not every dream needs the same depth:

| Phase | Metaphor | What happens | Status |
|---|---|---|---|
| 🌤 Light sleep | dozing off | cheap pass: `scan`, dedupe check, `verify` | v0.1 |
| 🌙 Deep sleep | actual consolidation | `extract` → digest → `remember`/merge → `trim` → journal | v0.1 |
| ✨ REM | cross-session linking | connect memories from *different* sessions into richer topics; surface contradictions | planned |

A dream is bounded by a **budget** (tokens/time) so dreaming never eats the
whole window. `dreamcastle next` makes short dreams cheap: pick up where the
last one stopped.

## Skills (portable agent recipes)

dreamcastle ships four skills in the [Agent Skills](https://agentskills.io)
format — portable across pi, Claude Code, and any compliant agent. Skills are
*recipes*; the CLI/MCP tools are *hands*:

| Skill | What it does |
|---|---|
| `agent-remember` | Write memories the right way: provenance, confidence tags, merge-first |
| `agent-nap` | Clean enormous messy inputs into faithful versions — with an auditable receipt of everything removed |
| `agent-dream` | The full session-consolidation loop |
| `agent-consult` | Read-only castle queries with provenance intact |
| `agent-timesheet` | Generate a weekly timesheet `.xlsx` (zero deps, live SUM totals) |

Install (pi discovers `~/.agents/skills/`; other agents have their own dirs):

```bash
mkdir -p ~/.agents/skills && cp -r /path/to/dreamcastle/skills/* ~/.agents/skills/
```

`dreamcastle skills` lists them from anywhere.

## Case study: the 2am timesheet

A real nap, end to end ([examples/nap-timesheet-story.md](examples/nap-timesheet-story.md)):
a 290-character typo-riddled request ("tinesheet template in excek…") went
through `agent-nap` → 195 characters of clean intent (~33% fewer tokens
*before the LLM ever sees it*) → `agent-timesheet` consumed the clean prompt
and produced a working `.xlsx` with live SUM totals. Naps parse before the
model, so every downstream turn is cheaper — and the noise that causes
hallucinations never enters the conversation. The raw input and a receipt of
every removal stay in the castle: cleanup you can audit.

## Architecture

```
        ┌────────────────────────────────────────────────┐
        │                    agent                       │
        │   reads AGENTS.md, runs the dream loop         │
        └───────┬────────────────────────────▲───────────┘
                │ scan/extract/trim/…        │ digests, memories
                ▼                            │
        ┌────────────────────────────────────────────────┐
        │              dreamcastle CLI                   │
        │   one python file, stdlib only, append-only    │
        └───────┬────────────────────────┬───────────────┘
                ▼                        ▼
        session sources            the castle  (~/.dreamcastle)
        pi JSONL sessions          memories/    durable memory, one file per topic
        (adapters; more later)     sessions/    digests, dream logs, trim logs
                                   config.json
```

- **The CLI** (`./dreamcastle`) is deliberately a single file: drop-in,
  auditable, hackable. No install step, no dependency tree.
- **Session sources** are pluggable. v1 parses pi's JSONL session trees
  (see `docs/architecture.md`); codex/claude-code/etc. are adapter work.
- **The castle** is the store: markdown memories + JSONL logs. Human-readable,
  git-friendly ("commit your dreams"), editable by hand or by any agent.

Docs: [architecture](docs/architecture.md) · [memory model](docs/memory-model.md)

## Command reference

| Command | Purpose |
|---|---|
| `init [--force]` | Create the castle store |
| `scan [--json]` | Sessions: age, messages, ~tokens, dreamed? |
| `next` | What should the agent do next? |
| `extract <session>` | Write a consolidation digest |
| `trim <session> [--apply]` | Propose / apply context trims (append-only) |
| `remember --topic T --text "…" [--confidence C] [--source S]` | Append a durable memory |
| `recall <query>` | Search memories |
| `verify` | Stale path/source check across memories |
| `mark-dreamed <session> [--note]` | Log that consolidation happened |
| `status` | Castle overview |

## Roadmap

- **v0.2 — naps & portable skills. ✅ released** — `nap prepare/finish`
  (auditable cleanup passes with mandatory receipts) and the four Agent
  Skills above.
- **v0.3 — MCP server & dream journal.** `dreamcastle mcp` (stdio) exposing
  the primitives + nap as tools for any MCP agent; narrative dream logs;
  `--budget` caps for dreams.
- **v0.4 — git-backed store & forgetting curve.** Versioned memories
  ("commit your dreams"); recall tracking; `audit` for contradictions and
  stale re-verification.
- **v0.5 — multi-agent & privacy.** Namespaced castles + locking (two agents
  can't dream the same session); `scrub` redacts secrets/PII from tool output;
  session adapters (codex, claude code).
- **v1.0 — stable memory format** + migration tooling.

## Development

```bash
python3 -m unittest discover -s tests -v   # smoke tests (stdlib only)
```

Tests exercise the real CLI end-to-end against synthetic sessions in temp
dirs. Contributions welcome — see the agent manual for the design rules
you'll be held to (append-only, provenance, no destructive defaults).

## License

MIT — see [LICENSE](LICENSE).

---

*Dream well. A castle is only as strong as the memories it keeps.*
