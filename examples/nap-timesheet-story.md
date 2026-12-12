# Case study: the 2am timesheet nap

A real end-to-end run of the dreamcastle pipeline: messy input → `agent-nap`
→ clean prompt → `agent-timesheet` → working deliverable. Included because it
shows *why* napping before the LLM matters: token savings and fewer
hallucination vectors, with an audit trail.

## 1. The raw input (290 chars, preserved verbatim at `naps/a139b6c3/raw.md`)

> hey agent whatsbup im all thumbs tonight the biss ehanys me to write a new
> tinesheet template in excek i suck at xcel. cant yiu help create a weekely
> timesheet that has cells for jira tickes> ,and hours and description and
> then total the hours. oh yea yhe name of the developer to. thanks.

## 2. What the nap did (receipt at `naps/a139b6c3/receipt.json`)

**Removed** (fluff, zero information content):
greeting, "im all thumbs tonight", "i suck at xcel", "thanks.", and the
motivation clause ("the boss enforces me to") — context, not a requirement.

**Fixed** (typos, none of them ambiguous):
`tinesheet→timesheet`, `excek→Excel`, `tickes→tickets`, `weekely→weekly`,
`yhe→the`, stray `>` and `,and` punctuation.

**Preserved** (every requirement): weekly template, Excel format,
developer-name field, Jira ticket cells, hours + description columns,
automatic hour total. **Added**: nothing.

## 3. The clean prompt (195 chars — what any agent actually consumes)

> Create a weekly timesheet template in Excel with the following:
>
> - A field for the developer's name
> - Columns for Jira ticket, hours, and description
> - Automatic total of the hours (sum formula)

## 4. The token math

| | chars | ~tokens (chars/4) |
|---|---|---|
| raw prompt | 290 | ~73 |
| napped prompt | 195 | ~49 |

That's ~33% off *this* prompt — but the real win scales with size and turns:

- **Pre-LLM parsing**: the model only ever sees the cleaned version. On a
  huge pasted context (say 40k chars napped to 8k), that's ~8k tokens saved
  *per model call* — and conversations run many calls. One nap, multiplied
  by every subsequent turn.
- **Noise is a hallucination vector**: "tickes>" and "biss ehanys" force the
  model to spend reasoning on decoding instead of the task — and decoded
  guesses are where confabulation starts. Clean input, clean reasoning.
- **One-time cost**: the nap is a single reasoning pass. Everything after it
  is cheaper and cleaner.

## 5. The deliverable

`agent-timesheet` consumed the clean prompt and generated
`weekly-timesheet.xlsx` with zero dependencies (stdlib `zipfile` + OOXML):
Developer/Week-of fields, Jira Ticket | Description | Hours columns, bordered
input rows, and a live `=SUM()` total row. Regenerating with `--rows 20`
correctly extended the formula range to `SUM(C6:C25)` — verified.

## 6. The audit trail

```
~/.dreamcastle/naps/a139b6c3/
├── raw.md        # original 290 chars, untouched
├── clean.md      # the 195-char cleaned prompt
├── receipt.json  # removed/fixed/merged/notes — what changed and why
└── nap.json      # metadata + status
```

If the cleaned prompt ever loses something important, the raw is right there
and the receipt says exactly what was dropped and why. Naps are reversible
and explainable — that's the difference between cleanup and data loss.
