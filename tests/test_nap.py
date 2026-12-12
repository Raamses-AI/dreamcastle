#!/usr/bin/env python3
"""Tests for the nap (auditable cleanup) and skills commands."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = str(Path(__file__).resolve().parent.parent / "dreamcastle")


class NapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="dreamcastle-nap-"))
        self.store = self.tmp / "castle"
        self.env = dict(os.environ, DREAMCASTLE_STORE=str(self.store))
        subprocess.run([sys.executable, CLI, "init"], env=self.env,
                       capture_output=True, check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cli(self, *args, expect=0, stdin=None):
        r = subprocess.run([sys.executable, CLI, *args], env=self.env,
                           capture_output=True, text=True, input=stdin)
        if expect is not None:
            self.assertEqual(r.returncode, expect,
                             f"cmd {args}\nstdout: {r.stdout}\nstderr: {r.stderr}")
        return r

    def prepare(self, text):
        r = self.run_cli("nap", "prepare", "--title", "test", stdin=text)
        m = re.search(r"nap ([0-9a-f]+) prepared", r.stdout)
        self.assertIsNotNone(m, r.stdout)
        return m.group(1)

    def test_prepare_preserves_raw(self):
        raw_text = "helo wrld, this prompt is HUGE and full of typos and irrelvant data!!!"
        nid = self.prepare(raw_text)
        saved = self.store / "naps" / nid / "raw.md"
        self.assertTrue(saved.exists())
        self.assertEqual(saved.read_text(), raw_text)

    def test_finish_rejects_missing_or_empty_receipt(self):
        nid = self.prepare("some big messy prompt here")
        # missing receipt file
        self.run_cli("nap", "finish", nid, "--receipt", "/nonexistent.json",
                     "--clean", "/dev/null", expect=1)
        # receipt without removed/fixed -> silent data loss, refused
        bad = self.tmp / "bad.json"
        bad.write_text('{"notes": "nothing"}')
        r = self.run_cli("nap", "finish", nid, "--receipt", str(bad),
                         "--clean", "/dev/null", expect=1)
        self.assertIn("silent data loss", r.stderr)

    def test_finish_saves_clean_and_receipt(self):
        raw = self.tmp / "messy.txt"
        raw.write_text("helo wrld!!! " + ("irrelevant filler. " * 100))
        nid = self.prepare(raw.read_text())

        clean = self.tmp / "clean.txt"
        clean.write_text("Hello world. [100 filler sentences removed — see receipt]")
        receipt = self.tmp / "receipt.json"
        receipt.write_text(json.dumps({
            "removed": ["100x 'irrelevant filler.' — no information content"],
            "fixed": ["helo -> Hello", "!!! removed"],
            "merged": [],
            "notes": "all constraints preserved; none were present in input",
        }))
        r = self.run_cli("nap", "finish", nid, "--receipt", str(receipt),
                         "--clean", str(clean))
        self.assertIn("Hello world.", r.stdout)  # clean text goes to stdout

        ndir = self.store / "naps" / nid
        self.assertEqual((ndir / "clean.md").read_text(), clean.read_text())
        saved = json.loads((ndir / "receipt.json").read_text())
        self.assertEqual(saved["napId"], nid)
        self.assertGreater(saved["inputChars"], saved["outputChars"])
        meta = json.loads((ndir / "nap.json").read_text())
        self.assertEqual(meta["status"], "finished")

    def test_finish_with_topic_writes_memory(self):
        nid = self.prepare("clean this: the build needs CUDA 12.4")
        receipt = self.tmp / "r.json"
        receipt.write_text('{"removed": [], "fixed": [], "notes": "clean"}')
        clean = self.tmp / "c.txt"
        clean.write_text("The build needs CUDA 12.4.")
        self.run_cli("nap", "finish", nid, "--receipt", str(receipt),
                     "--clean", str(clean), "--topic", "build-needs")
        mem = self.store / "memories" / "build-needs.md"
        self.assertTrue(mem.exists())
        text = mem.read_text()
        self.assertIn("CUDA 12.4", text)
        self.assertIn(f"src: nap:{nid}", text)

    def test_nap_list(self):
        self.prepare("something messy")
        r = self.run_cli("nap", "list")
        self.assertIn("prepared", r.stdout)

    def test_skills_lists_bundled_skills(self):
        r = self.run_cli("skills")
        for name in ("agent-remember", "agent-nap", "agent-dream", "agent-consult"):
            self.assertIn(name, r.stdout)
        self.assertIn("~/.agents/skills", r.stdout)


if __name__ == "__main__":
    unittest.main()
