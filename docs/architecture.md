# Architecture

dreamcastle is deliberately small: **one Python file, stdlib only, append-only
by construction.** This doc explains why, and how the pieces fit.

## Components

```
dreamcastle (CLI)
├── session parsing      pi JSONL trees → header, entries, leaf, active branch
├── digests              active branch → consolidation worksheet (markdown)
├── trimming             old tool results → appended context_edit entries
├── memory store         markdown topics with provenance + confidence headers
└── housekeeping         verify (stale refs), status, next (state guide)
```

### Single file, on purpose

- **Auditable**: an agent (or human) can read the whole tool before trusting
  it with memory.
- **Drop-in**: `chmod +x && ./dreamcastle init`. No venv, no pip, no node.
- **Hackable**: adapters and commands are plain functions; forking is trivial.

If it grows past ~2k lines, split into `src/dreamcastle/` with the CLI as a
thin wrapper — but the zero-install property must survive.

## Session parsing (pi adapter)

Pi stores sessions as JSONL under `~/.pi/agent/sessions/--<cwd>--/<ts>_<id>.jsonl`.
Each line is an entry: a `session` header, then a tree of `message`,
`compaction`, `branch_summary`, `context_edit`, `usage`, `custom`,
`custom_message`, `label`, `session_info` entries linked by `id`/`parentId`.

The parser (`parse_session`) builds:

- `by_id`: id → entry
- `children`: parentId → [child ids]
- **leaf**: entries with no children; if several, the latest timestamp
- **active branch**: leaf walked up to the root (what the model actually sees)

Legacy v1 files (no ids) fall back to file order. Malformed lines are skipped
with a warning, never fatal.

**Adapter interface** (for other agents): produce a dict with the same shape —
`header`, `entries`, `by_id`, `leaf_id`, `branch` — where branch entries carry
`type`, `timestamp`, and either `message` (pi-style) or a normalized
`{role, text}`. Everything downstream (digests, stats, trim candidates) works
off that shape.

## Digests

`extract` renders the active branch into `sessions/<id>/digest-<ts>.md`:
metadata, tool-usage histogram, files touched (from `toolCall` arguments),
existing compaction summaries, then a truncated transcript (user messages get
more room than tool results — user intent is the highest-signal signal). The
digest ends with a **consolidation worksheet** so the agent knows exactly what
to do with it. Digests are inputs to reasoning, not reasoning itself.

## Trimming: append-only by construction

Pi supports `context_edit` entries: append-only records that omit (`replacement:
null`) or replace an earlier entry *in model context only*. Raw history, UI,
exports, and accounting are untouched.

`trim --apply` therefore:

1. Finds `toolResult` messages on the active branch older than the recent tail
   (`--keep`, default 10) and larger than `--min-chars` (default 1200).
2. Skips anything already targeted by a prior `context_edit`.
3. Appends `context_edit` entries chained from the current leaf
   (`parentId` = previous appended edit, then leaf), so the tree stays valid
   and the new leaf is the last edit.
4. Logs the operation to `sessions/<id>/trims.jsonl`.

Undo = delete those entries from the JSONL (or ignore them). The original
conversation is never at risk.

**Never trimmed**: user messages, system messages, the recent tail, anything
below the size threshold, anything already edited.

## The castle (store layout)

```
~/.dreamcastle/
├── config.json                 store config (sessionDir, trim defaults)
├── memories/<topic>.md         durable memory; one ## section per memory
├── sessions/<session-id>/
│   ├── digest-<ts>.md          extract outputs
│   ├── dream.json              mark-dreamed record
│   └── trims.jsonl             trim operation log
├── naps/<nap-id>/
│   ├── raw.md                  preserved original input
│   ├── clean.md                cleaned output
│   ├── receipt.json            what was removed/fixed/merged (mandatory)
│   └── nap.json                nap metadata + status
└── logs/                       reserved
```

Session ids come from the session header (fallback: filename stem). Store
contents are never rewritten by the CLI except `config.json` under `init
--force`.

## Naps

A nap is a quick, auditable cleanup pass over a huge messy input (prompt,
pasted context, log chunk) — the "power nap" between deep dreams. The CLI
never touches the content; the agent does the cleaning. `nap prepare`
preserves the raw input verbatim; the agent cleans it and submits a **receipt**
(JSON listing removed/fixed/merged items); `nap finish` stores clean output +
receipt and prints the clean text. A receipt without `removed`/`fixed` content
is refused — a nap without one is silent data loss. Naps are ephemeral unless
`--topic` promotes the clean version into memory (with `src: nap:<id>`).

## Skills layer

`skills/` holds portable recipes in the Agent Skills format (SKILL.md +
frontmatter): `agent-remember`, `agent-nap`, `agent-dream`, `agent-consult`.
Skills are documentation-as-procedure — they tell any compliant agent (pi,
Claude Code, …) how to orchestrate the CLI tools. The planned MCP server
(v0.3) will expose the same primitives as tools; skills remain the recipe
layer on top.

## Concurrency & multi-agent (planned)

Today: one dreamer at a time is assumed (no locking). v0.4 plan: per-agent
namespaces (`sessions/<agent>/<id>/`) plus a lockfile on sessions being
dreamed, so multiple agents can share or partition a castle safely.

## What dreamcastle will never do

- Delete or rewrite session files.
- Upload anything.
- Make consolidation decisions itself (that's the agent's job; the CLI only
  prepares inputs and applies decisions).
- Trim without an explicit `--apply`.
