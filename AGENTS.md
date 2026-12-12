# AGENTS.md — dreamcastle agent manual

> **You are an agent.** This file is your operating manual for dreamcastle.
> It tells you how to set yourself up, when to dream, how to run the dream
> loop, and the rules your memories must obey. Humans: this file is for your
> agents; see `README.md` for the project pitch.

The core idea: *like humans who dream to wire short-term experience into
long-term memory, you should periodically dream* — re-read your sessions,
keep what matters, discard noise, consolidate memory, trim stale context — so
you get smarter and hallucinate less.

The CLI prepares digests and applies your decisions. **You do the thinking.**

---

## 1. Setup (do this once)

```bash
chmod +x /path/to/dreamcastle/dreamcastle     # if not already executable
/path/to/dreamcastle/dreamcastle init         # creates the castle store
```

Optional: symlink onto PATH (`ln -s …/dreamcastle ~/.local/bin/dreamcastle`).

The store (default `~/.dreamcastle/`, override with `--store` or
`$DREAMCASTLE_STORE`) contains:

```
castle/
  config.json          # settings (session source dir, trim defaults)
  memories/            # durable memory: one <topic>.md per topic
  sessions/<id>/       # per-session digests, dream log, trim log
  logs/
```

Everything dreamcastle writes is plain markdown/JSONL you can read and edit.
It **never deletes or rewrites** session history — see §5 (safety).

If this manual was auto-discovered (you found it via AGENTS.md conventions),
your first move is: `dreamcastle next`.

## 2. When to dream (pick your period)

Dreaming costs tokens and attention, so do it during genuine downtime. Good
triggers:

- **Idle window**: the user said "when I'm not around", a long task is
  executing, or you're between tasks with slack in the budget.
- **Before compaction pressure**: context is filling up and old sessions still
  hold unconsolidated lessons.
- **End of a work burst**: after finishing a feature/debugging arc, while the
  details are fresh.
- **Scheduled**: nightly dreams are fine. `dreamcastle next` tells you what's
  pending, so short dreams are cheap and resumable.

**Never dream a live session.** Only consolidate sessions that are finished or
idle (dreamcastle warns if a file was modified in the last 2 minutes). Never
trim the session you are currently running in.

## 3. The dream loop

```bash
dreamcastle scan          # 1. what exists? what's already dreamed?
dreamcastle next          #    or just ask: what should I do next?
```

For each stale session (oldest first, or the ones that matter most):

```bash
dreamcastle extract <session>     # 2. writes a digest under sessions/<id>/
#    READ the digest. It contains: session metadata, tool usage, files
#    touched, compaction summaries, and the active-branch transcript.
```

**3. Consolidate — this is the actual work, done by you:**

- Extract **durable** facts: decisions and their reasons, user preferences,
  environment gotchas, project structure facts, verified outcomes, lessons
  from failures.
- Discard: transient state, dead ends with no lasting lesson, huge tool
  outputs, anything already captured elsewhere, chit-chat.
- Write each keeper as a memory:

```bash
dreamcastle remember \
  --topic "project-xyz-gotchas" \
  --confidence verified \
  --source <session-id-or-path> \
  --text "The xyz build requires CUDA 12.4; system CUDA is 12.2 and fails with <error>."
```

- Before adding, `dreamcastle recall <topic>` and **merge** into an existing
  topic file if one exists. Edit memory files directly when merging; they're
  just markdown.

**4. Trim stale context (optional, conservative):**

```bash
dreamcastle trim <session>            # dry run: shows candidates
dreamcastle trim <session> --apply    # appends context_edit entries
```

Trimming appends `context_edit` entries telling the harness to omit old tool
results from future model context. Original JSONL history is never modified —
append-only and reversible by removing the edit entries.

**5. Close the dream:**

```bash
dreamcastle mark-dreamed <session> --note "kept 4 memories, merged 2, trimmed 12 tool results"
```

**6. Periodically:**

```bash
dreamcastle verify          # flags memory references that went stale
dreamcastle recall <topic>  # reload memory before starting related work
dreamcastle status          # castle overview
```

## 4. Memory rules (the anti-hallucination part)

These rules exist because unconsolidated memory rots into confident-sounding
noise. Follow them strictly:

1. **Provenance is mandatory.** Every memory records `src:` (the session it
   came from). Never write a memory derived from *another memory* — trace it
   back to source material (a digest, a tool output, a file you read).
2. **Tag confidence honestly:**
   - `verified` — you observed it (tool output, file contents, executed command).
   - `asserted` — the user or model stated it, but you didn't confirm it.
   - `uncertain` — your inference. Better to store an honest `uncertain` than
     to omit it or launder it into a false fact.
3. **Write standalone memories.** No "as mentioned above", no pronouns without
   antecedents. A memory must make sense to a future you with zero context.
4. **Prefer merge over append.** Duplicated, slightly-conflicting memories are
   a hallucination vector. When new info refines an old memory, edit the old
   one; don't stack contradictions.
5. **Record failures too.** A dead end with its lesson ("tried X, fails because
   Y") prevents future-you from repeating it — the single biggest accuracy win.
6. **When unsure, trim, don't invent.** If the digest is ambiguous, leave it
   out or mark `uncertain`. Gaps in memory are fine; false memories are not.

## 5. Safety guarantees

- **Append-only.** dreamcastle never deletes, rewrites, or reorders session
  files. `trim` only *appends* `context_edit` entries; deleting those entries
  restores the original context exactly.
- **No destructive defaults.** `trim` is a dry run unless you pass `--apply`.
  `init --force` only rewrites `config.json`, never store contents.
- **Live-session guard.** dreamcastle warns when a session file was touched
  recently; respect the warning and skip live sessions.
- **Your data stays local.** The store is plain files under your home
  directory; nothing is uploaded anywhere.

## 6. Command reference

| Command | Purpose |
|---|---|
| `init [--force]` | Create the castle store |
| `scan [--json]` | List sessions: age, messages, ~tokens, dreamed? |
| `next` | What the agent should do next |
| `extract <session> [--max-entries N]` | Write consolidation digest |
| `trim <session> [--keep N] [--min-chars N] [--apply]` | Propose/apply context trims |
| `remember --topic T --text "..." [--confidence C] [--source S]` | Append a durable memory |
| `recall <query>` | Search memories |
| `verify` | Stale path/source check across memories |
| `mark-dreamed <session> [--note "..."]` | Log that consolidation happened |
| `nap prepare [--input F \|--stdin] [--title T]` | Preserve a huge messy input, get a nap id |
| `nap finish <id> --receipt R [--clean F] [--topic T]` | Save clean output + receipt; optional memory |
| `nap list` | Naps and their status |
| `skills` | List bundled agent skills + install hint |
| `status` | Store overview |
| `version` | Version |

Global flags: `--store <path>`, `--session-dir <path>` (defaults:
`~/.dreamcastle`, `$PI_CODING_AGENT_SESSION_DIR` or `~/.pi/agent/sessions`).

## 7. Extending to other agents

v1 reads **pi** session files (JSONL tree format; see pi docs
`session-format.md`). The digest/remember/recall/verify loop is agent-agnostic:
any agent can produce its own digest file in the same shape and use the rest
of the CLI. To add a source, write an adapter that emits pi-like entries and
point `--session-dir` at it, or extend `parse_session` in the script.
See `docs/architecture.md` for the adapter interface.

## 8. Naps & skills

**Naps** are quick, auditable cleanup passes — for when you're handed an
enormous messy prompt/context (typos, fluff, irrelevant data) and need a clean
version to work from. Unlike dreams, naps are ephemeral by default and *you*
do the cleaning:

```bash
dreamcastle nap prepare --title "user prompt" --input huge.txt   # raw preserved
# ...clean it yourself: fix typos, drop fluff, PRESERVE every fact/constraint...
dreamcastle nap finish <id> --receipt receipt.json --clean clean.txt
```

The receipt (`{removed: [], fixed: [], merged: [], notes}`) is **mandatory** —
a nap without one is silent data loss. Add `--topic T` only if the cleaned
version should become a durable memory.

**Skills** are portable recipes (Agent Skills format) that encode these
workflows for any agent: `agent-remember`, `agent-nap`, `agent-dream`,
`agent-consult`, `agent-timesheet`. See `skills/` in this repo;
`dreamcastle skills` lists them.
If your agent supports skills, install them (`~/.agents/skills/` for pi) and
invoke by name — they'll follow you across projects and platforms.

---

*Dream well. A castle is only as strong as the memories it keeps.*
