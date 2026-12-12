---
name: agent-nap
description: Clean an enormous, messy prompt or context window (typos, fluff, irrelevant data) into a concise, faithful version with an auditable receipt of everything removed. Use when handed a huge raw input to work from, when asked to "tidy up", "clean", or "summarize faithfully" a prompt or document, or before consuming a massive pasted context.
---

# agent.nap

A nap is a quick cleanup pass — not a dream. Nothing enters memory unless you
explicitly ask for it. The raw input is always preserved, so every nap is
auditable and reversible.

## Procedure

1. **Preserve the raw input** (nothing is ever lost):

   ```bash
   dreamcastle nap prepare --title "<short title>" --input <file>
   # or: cat huge.txt | dreamcastle nap prepare --title "..."
   ```

   Note the nap id it prints.

2. **Clean the input yourself** — you are the reasoner, the CLI never touches
   the content. Rules:
   - Fix typos and grammar. Remove fluff, boilerplate, repeated content, and
     irrelevant data.
   - **PRESERVE every fact, constraint, requirement, negation, number, name,
     and deadline.** A dropped "do NOT touch prod" is a catastrophe.
   - **NEVER add information that was not in the raw input.** No inference
     dressed up as content.
   - When unsure whether a chunk is relevant, KEEP it and flag it in the
     receipt instead of dropping it.

3. **Write a receipt** (JSON file) listing exactly what you did:

   ```json
   {
     "removed": ["<chunk/thing dropped + why>", "..."],
     "fixed":   ["<typo or factual corrections applied>", "..."],
     "merged":  ["<duplicates merged>", "..."],
     "notes":   "<anything the caller must know>"
   }
   ```

4. **Finish and deliver the clean text** (prints to stdout):

   ```bash
   dreamcastle nap finish <nap-id> --receipt receipt.json --clean clean.txt
   ```

   Only add `--topic <topic>` if the cleaned version should become a durable
   memory (it is stored with `src: nap:<id>` and confidence `asserted` by
   default — downgrade to `uncertain` if the raw input itself was shaky).

## Hard rules

- **The receipt is mandatory.** A nap without a receipt is silent data loss.
- **Ephemeral by default.** Naps do not write memories unless `--topic` is passed.
- The raw input is never deleted; receipts make every nap explainable.
