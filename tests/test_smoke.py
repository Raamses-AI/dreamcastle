#!/usr/bin/env python3
"""End-to-end smoke tests for dreamcastle. Run with:
   python3 -m unittest discover -s tests -v
Exercises the real CLI via subprocess against synthetic sessions in temp dirs.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = str(Path(__file__).resolve().parent.parent / "dreamcastle")


def make_session(path: Path, session_id: str, n_tool_results: int = 6, big: bool = True):
    """Write a synthetic pi-style session: header + user/assistant/toolResult cycle."""
    entries = []
    pid = None

    def add(e):
        nonlocal pid
        e["id"] = f"e{len(entries):04d}"
        e["parentId"] = pid
        e["timestamp"] = f"2026-12-10T10:{len(entries):02d}:00Z"
        entries.append(e)
        pid = e["id"]

    header = {"type": "session", "version": 3, "id": session_id,
              "timestamp": "2026-12-10T10:00:00Z", "cwd": "/tmp"}
    for i in range(n_tool_results * 2):
        if i % 2 == 0:
            add({"type": "message", "message": {"role": "user", "content": f"task {i}", "timestamp": 1}})
        else:
            body = "x" * (2000 if big else 50)
            add({"type": "message", "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": f"ok {i}"},
                            {"type": "toolCall", "id": f"c{i}", "name": "bash",
                             "arguments": {"command": "make test"}}],
                "timestamp": 1}})
            add({"type": "message", "message": {
                "role": "toolResult", "toolCallId": f"c{i}", "toolName": "bash",
                "content": [{"type": "text", "text": body}], "isError": False, "timestamp": 1}})
    with path.open("w") as f:
        f.write(json.dumps(header) + "\n")
        for e in entries:
            f.write(json.dumps(e) + "\n")


class DreamcastleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="dreamcastle-test-"))
        self.store = self.tmp / "castle"
        self.sessions = self.tmp / "sessions"
        self.sessions.mkdir()
        self.env = dict(os.environ, DREAMCASTLE_STORE=str(self.store))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cli(self, *args, expect=0):
        r = subprocess.run([sys.executable, CLI, *args], env=self.env,
                           capture_output=True, text=True)
        if expect is not None:
            self.assertEqual(r.returncode, expect,
                             f"cmd {args}\nstdout: {r.stdout}\nstderr: {r.stderr}")
        return r

    def init(self):
        self.run_cli("--session-dir", str(self.sessions), "init")
        self.assertTrue((self.store / "config.json").exists())

    def test_init_and_status(self):
        self.init()
        r = self.run_cli("status")
        self.assertIn("store:", r.stdout)

    def test_scan_finds_sessions(self):
        self.init()
        make_session(self.sessions / "s1.jsonl", "sess-one")
        r = self.run_cli("--session-dir", str(self.sessions), "scan", "--json")
        data = json.loads(r.stdout)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["id"], "sess-one")
        self.assertFalse(data[0]["dreamed"])

    def test_remember_recall_verify(self):
        self.init()
        self.run_cli("remember", "--topic", "gotchas", "--confidence", "verified",
                     "--source", "sess-x", "--text", "needs /definitely/missing/file.py")
        r = self.run_cli("recall", "needs")
        self.assertIn("gotchas.md", r.stdout)
        r = self.run_cli("verify")
        self.assertIn("STALE", r.stdout)  # planted missing path

    def test_trim_dry_run_and_apply(self):
        self.init()
        sess_path = self.sessions / "s2.jsonl"
        make_session(sess_path, "sess-trim", n_tool_results=6)
        before = sess_path.read_text()

        r = self.run_cli("--session-dir", str(self.sessions), "trim", "sess-trim",
                         "--keep", "2", "--min-chars", "1000")
        self.assertIn("candidates:", r.stdout)
        self.assertEqual(sess_path.read_text(), before)  # dry run changes nothing

        self.run_cli("--session-dir", str(self.sessions), "trim", "sess-trim",
                     "--keep", "2", "--min-chars", "1000", "--apply")
        lines = [json.loads(l) for l in sess_path.read_text().splitlines() if l.strip()]
        edits = [e for e in lines if e.get("type") == "context_edit"]
        self.assertGreater(len(edits), 0)
        # tree integrity: every parentId resolves
        ids = {e["id"] for e in lines if "id" in e}
        for e in lines:
            p = e.get("parentId")
            self.assertTrue(p is None or p in ids, f"orphan parent {p}")
        # original entries untouched: same count of non-edit lines at the front
        orig_prefix = [json.loads(l) for l in before.splitlines()]
        self.assertEqual(lines[:len(orig_prefix)], orig_prefix)

    def test_extract_writes_digest(self):
        self.init()
        make_session(self.sessions / "s3.jsonl", "sess-dig")
        self.run_cli("--session-dir", str(self.sessions), "extract", "sess-dig")
        digests = list((self.store / "sessions" / "sess-dig").glob("digest-*.md"))
        self.assertEqual(len(digests), 1)
        text = digests[0].read_text()
        self.assertIn("Consolidation worksheet", text)
        self.assertIn("sess-dig", text)

    def test_mark_dreamed_and_next(self):
        self.init()
        make_session(self.sessions / "s4.jsonl", "sess-md")
        r = self.run_cli("--session-dir", str(self.sessions), "next")
        self.assertIn("not yet dreamed", r.stdout)
        self.run_cli("--session-dir", str(self.sessions), "mark-dreamed", "sess-md",
                     "--note", "test dream")
        self.assertTrue((self.store / "sessions" / "sess-md" / "dream.json").exists())
        r = self.run_cli("--session-dir", str(self.sessions), "next")
        self.assertIn("tidy", r.stdout)

    def test_bad_confidence_rejected(self):
        self.init()
        self.run_cli("remember", "--topic", "t", "--text", "x",
                     "--confidence", "probably", expect=2)


if __name__ == "__main__":
    unittest.main()
