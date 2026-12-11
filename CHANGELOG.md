# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning
follows semver.

## [Unreleased]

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
