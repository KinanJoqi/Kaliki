import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from diagnostics import memory_info, render, snapshot


class StatusTests(unittest.TestCase):
    def test_units_and_schema(self):
        with tempfile.TemporaryDirectory() as root:
            proc = Path(root)
            (proc / "meminfo").write_text("MemTotal: 1024 kB\nMemAvailable: 511 kB\n")
            report = snapshot(proc, proc)
            self.assertEqual(report["memory"]["available_bytes"], 511 * 1024)
            self.assertGreater(report["disk"]["total_bytes"], 0)
            self.assertIn("Memory available", render(report))

    def test_missing_or_inconsistent_proc(self):
        with tempfile.TemporaryDirectory() as root:
            proc = Path(root)
            self.assertIsNone(memory_info(proc))
            (proc / "meminfo").write_text("MemTotal: 1 kB\nMemAvailable: 2 kB")
            self.assertIsNone(memory_info(proc))

    def test_batch_json(self):
        out = subprocess.check_output([sys.executable, "jarvis.py", "status", "--json"])
        self.assertEqual(json.loads(out)["schema"], 1)
