"""Execute in a terminal with python -m unittest -v."""
import asyncio
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from batch import DATA, parse_units, summarize
from concurrent_jobs import compute_partition, fetch_ids, processed, threaded
from measure import expected, retained, streaming
from supervise import launch


class TerminalLab(unittest.TestCase):
    def test_zero_is_valid(self):
        self.assertEqual(parse_units("0"), 0)
        for raw in ("-1", "?", ""):
            with self.assertRaises(ValueError):
                parse_units(raw)

    def test_audit_and_logs(self):
        with self.assertLogs("lab.batch", "INFO") as logs:
            result = summarize(DATA / "january.csv")
        self.assertEqual(result, dict(seen=5, accepted=3, rejected=2, units=16))
        self.assertEqual(sum("reject" in s and "WARNING" in s for s in logs.output), 2)
        self.assertFalse(any("A201" in s for s in logs.output))

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            summarize(DATA / "invalid.csv")

    def test_bad_record_width(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input with spaces.csv"
            source.write_text("account,units\nA,1,extra\nB,2\n", encoding="utf-8")
            status, result = launch(source, strict=True)
        self.assertEqual((status, result["units"]), ("HOLD", 2))

    def test_cli_policy(self):
        self.assertEqual(launch(DATA / "january.csv")[0], "READY")
        self.assertEqual(launch(DATA / "january.csv", strict=True)[0], "HOLD")
        self.assertEqual(launch(DATA / "february.csv", strict=True)[0], "READY")
        with self.assertRaises(RuntimeError):
            launch(DATA / "missing.csv")

    def test_invalid_cli_option(self):
        cmd = [sys.executable, str(DATA.parent / "batch.py"), "--misspelled"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)

    def test_independent_control_total(self):
        for n in (0, 1, 2, 99, 100, 107, 1003):
            self.assertEqual(retained(n), expected(n))
            self.assertEqual(streaming(n), expected(n))

    def test_thread_order(self):
        with self.assertLogs("lab.batch", "INFO"):
            rows = threaded(["february.csv", "january.csv"])
        self.assertEqual([r["units"] for r in rows], [20, 16])
        self.assertEqual(threaded([]), [])

    def test_thread_error(self):
        with self.assertRaises(ValueError):
            threaded(["invalid.csv"])

    def test_process_partitioning(self):
        self.assertEqual(processed(103, width=25), compute_partition((0, 103)))
        self.assertEqual(processed(0), 0)
        with self.assertRaises(ValueError):
            processed(50, width=0)

    def test_async_order(self):
        self.assertEqual(asyncio.run(fetch_ids(0)), [])
        self.assertEqual(asyncio.run(fetch_ids(3)), list(range(6)))


if __name__ == "__main__":
    unittest.main()
