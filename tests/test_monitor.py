import json
import unittest

from monitor.archive import connect, history, ingest
from monitor.pressure import analyze
from monitor.report import html_report


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        with open("examples/pressure.jsonl") as stream:
            self.records = [json.loads(row) for row in stream]

    def test_import_retry_and_filter(self):
        ingest(self.db, "A", reversed(self.records))
        self.assertEqual(ingest(self.db, "A", self.records)["duplicates"], len(self.records))
        rows = list(history(self.db, "A", "2026-03-01T10:01:00Z", "2026-03-01T10:03:00Z"))
        self.assertEqual(len(rows), 2)
        self.assertEqual(list(history(self.db, "B")), [])

    def test_conflict_rolls_back(self):
        first, second = self.records[:2]
        ingest(self.db, "A", [first])
        with self.assertRaises(ValueError):
            ingest(self.db, "A", [second, {**first, "system": "changed"}])
        self.assertEqual(len(list(history(self.db, "A"))), 1)

    def test_gap_hysteresis_and_missing_memory(self):
        ingest(self.db, "A", self.records)
        data = analyze(history(self.db, "A"))
        self.assertEqual(data["gaps"], 1)
        disk = data["metrics"]["disk"]["episodes"]
        self.assertEqual([x["ended_by"] for x in disk], ["recovered", "time-gap", "end-of-series"])
        self.assertEqual(disk[0]["samples"], 3)
        self.assertEqual(data["metrics"]["memory"]["episodes"][0]["ended_by"], "missing")
        self.assertIn("&lt;demo&gt;", html_report("<demo>", data))

    def test_invalid_archive(self):
        with self.assertRaises(ValueError):
            ingest(self.db, "A", [{**self.records[0], "recorded_at": "2026-01-01"}])
        with self.assertRaises(ValueError):
            list(history(self.db, "A", "2026-01-02T00:00:00Z", "2026-01-01T00:00:00Z"))
        with self.assertRaises(ValueError):
            analyze([], 20, 10)
