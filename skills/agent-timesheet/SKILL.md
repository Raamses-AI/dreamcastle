---
name: agent-timesheet
description: Generate a weekly timesheet template as a real .xlsx file with zero dependencies (stdlib only). Output includes developer-name and week-of fields, Jira ticket / description / hours columns, bordered input rows, and an automatic SUM total. Use when asked for a timesheet, timesheet template, weekly hours spreadsheet, or any simple Excel deliverable.
---

# agent.timesheet

Produce a working weekly timesheet `.xlsx` with no external packages — the
script writes OOXML directly via `zipfile` and self-validates (zip integrity +
XML parse of every part) before exiting.

## Usage

```bash
python3 <this-skill-dir>/scripts/make_timesheet.py --out /path/to/weekly-timesheet.xlsx
```

Options:

| Flag | Default | Meaning |
|---|---|---|
| `--out PATH` | `./weekly-timesheet.xlsx` | where to write the file |
| `--rows N` | `12` | number of input rows (ticket/description/hours) |
| `--title "..."` | `Weekly Timesheet` | sheet title text |

## What the output contains

- Title row, **Developer:** and **Week of:** fields
- Header row: **Jira Ticket | Description | Hours** (bold, shaded)
- N bordered input rows (hours column formatted `0.0`)
- **TOTAL** row with a live `=SUM()` formula over the hours column

## Notes

- Re-running with a larger `--rows` replaces the file; tell the user to close
  it in Excel first if it was open.
- The formula range scales with `--rows`, so totals stay correct.
- This is a template generator, not an xlsx library. For other spreadsheet
  shapes, adapt the script's `cell()`/`sheet` builders (they are small and
  dependency-free) rather than reaching for openpyxl.
