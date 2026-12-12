# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning
follows semver.

## [Unreleased]

### Added
- `nap finish` now reports token estimates and the size reduction — the
  pre-LLM savings — alongside the character count.
- Case study: `examples/nap-timesheet-story.md` — the 2am timesheet nap,
  end to end, with token math and audit trail; linked from the README.

## [0.2.1] - 2026-12-11

### Added
- `agent-timesheet` skill: generates a weekly timesheet `.xlsx` with zero
  dependencies (stdlib zipfile + OOXML). Configurable rows/title/output,
  live `=SUM()` total, self-validating output. Born from a real 2am
  typo-riddled prompt that went through `agent-nap` first.

## [0.2.0] - 2026-12-11

### Added
- `nap prepare/finish/list`: auditable cleanup passes over huge messy inputs.
  Raw input preserved; finish requires a receipt (`removed`/`fixed`/`merged`/
  `notes`) — refused otherwise ("a nap without a receipt is silent data
  loss"). Optional `--topic` promotes the clean version to a durable memory
  with `src: nap:<id>` provenance.
- Four portable Agent Skills in `skills/`: `agent-remember`, `agent-nap`,
  `agent-dream`, `agent-consult`.
- `dreamcastle skills` command: list bundled skills + install hint.
- Tests for nap flow and skills listing (13 tests total).

## [0.1.0] - 2026-12-11

### Added
- `dreamcastle` CLI (single-file, stdlib only): `init`, `scan`, `next`,
  `extract`, `trim`, `remember`, `recall`, `verify`, `mark-dreamed`, `status`.
- Pi session adapter: JSONL tree parsing, active-branch extraction, token
  estimates, tool/file stats.
- Append-only session trimming via pi `context_edit` entries (dry-run default,
  `--apply` opt-in, keep-recent tail, size threshold).
- Memory store: markdown topics with provenance (`src:`) and confidence tags
  (`verified`/`asserted`/`uncertain`).
- `AGENTS.md` agent manual: setup, dream loop, memory rules, safety guarantees.
- Docs: architecture, memory model. Examples: sample memory topic, dream log.
- End-to-end smoke tests (unittest, subprocess-based).
