"""Exercise the actual downloads in new temporary folders with no server."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
KITS = ROOT / "site/kits"


def rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def run(folder, *args, fails=False):
    proc = subprocess.run([sys.executable, "-B", *args], cwd=folder, text=True,
                          capture_output=True, timeout=25)
    if bool(proc.returncode) != fails:
        raise AssertionError(f"{folder.name} {args} returned {proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout + proc.stderr


class ProjectChecks(unittest.TestCase):
    def unpack(self, key):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name) / ("project-" + key)
        with ZipFile(KITS / (key + ".zip")) as archive:
            self.assertIsNone(archive.testzip())
            archive.extractall(temp.name)
        return folder

    def test_downloads(self):
        site = (ROOT / "site/projects.js").read_text(encoding="utf-8")
        catalog = json.loads((ROOT / "projects/catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(site.strip().removeprefix("const projects = ").rstrip(";")), catalog)
        self.assertEqual([p["id"] for p in catalog], [f"{i:02}" for i in range(1, 11)])
        self.assertIn('href="kits/', (ROOT / "site/study.js").read_text(encoding="utf-8"))
        for p in catalog:
            with self.subTest(key=p["id"]):
                folder = self.unpack(p["id"])
                self.assertIn(p["title"], (folder / "README.md").read_text(encoding="utf-8"))
                self.assertIn(p["rules"], (folder / "MAPPING.md").read_text(encoding="utf-8"))
                self.assertTrue(list((folder / "input").glob("*.csv")))
                for path in folder.rglob("*"):
                    if path.is_file():
                        source = ROOT / "projects" / p["id"] / path.relative_to(folder)
                        self.assertEqual(path.read_bytes(), source.read_bytes())
                run(folder, "starter.py")
                run(folder, "validate.py", fails=True)
                run(folder, "reference.py")
                run(folder, "validate.py")
                target = next((folder / "output").glob("*.csv"))
                with target.open("a", encoding="utf-8") as out:
                    out.write("bad,extra,row\n")
                self.assertIn(target.name, run(folder, "validate.py", fails=True))

    def fixture(self, key, name):
        return rows(ROOT / "projects" / key / "expected" / (name + ".csv"))

    def test_cleansing_batch_balances(self):
        self.assertEqual(len(self.fixture("01", "accepted")), 5)
        self.assertEqual(len(self.fixture("01", "rejected")), 6)
        self.assertEqual(self.fixture("01", "accepted")[2]["name"], "Maya, Dean")
        self.assertEqual([r["accepted"] for r in self.fixture("02", "audit")], ["2", "0", "2", "0"])
        self.assertEqual(len(self.fixture("02", "errors")), 8)

    def test_enrichment_and_history(self):
        self.assertEqual([r["customer_id"] for r in self.fixture("03", "consolidated")],
                         ["C01", "C01", "C02", "C04"])
        self.assertEqual([r["previous_version"] for r in self.fixture("04", "history")],
                         ["", "1", "3", "", "1"])
        events = self.fixture("05", "events")
        self.assertEqual(len(set(r["EVENT"] for r in events)), 11)
        self.assertEqual([r["EVENT"] for r in events if r["ORDER_ID"] == "O010"],
                         ["SIM_SWAP", "NUMBER_CHANGE", "UPGRADE"])

    def test_delta_reconciles(self):
        self.assertEqual([r["operation"] for r in self.fixture("06", "delta")],
                         ["UPDATE", "KEEP", "ADD", "DELETE", "UPDATE", "UPDATE"])
        self.assertEqual(len(self.fixture("06", "rejects")), 7)
        self.assertEqual([r["difference"] for r in self.fixture("06", "balance")], ["0", "0"])

    def test_chunk_tail(self):
        directory = self.unpack("07")
        run(directory, "generate.py", "--rows", "10001")
        run(directory, "reference.py", "--stress", "--chunk", "17")
        data = rows(directory / "stress/usage_totals.csv")
        self.assertEqual(sum(int(r["events"]) for r in data), 10001)
        self.assertEqual(sum(int(r["units"]) for r in data), sum(i * 17 % 997 for i in range(10001)))
        run(directory, "reference.py", "--chunk", "0", fails=True)

    def test_dynamic_config(self):
        directory = self.unpack("08")
        config = directory / "input/config.json"
        spec = json.loads(config.read_text(encoding="utf-8"))
        spec["fields"][-1]["min"] = 10
        spec["fields"].reverse()
        spec["target"] = "changed.csv"
        config.write_text(json.dumps(spec), encoding="utf-8")
        run(directory, "reference.py")
        data = rows(directory / "output/changed.csv")
        self.assertEqual(len(data), 2)
        self.assertEqual(next(iter(data[0])), "tenure")
        self.assertTrue((directory / "output/pipeline.log").exists())

    def test_restart(self):
        directory = self.unpack("09")
        self.assertIn("transform failed", run(directory, "reference.py", "--fail", "transform", fails=True))
        self.assertIn("extract skip\ntransform done\npublish done", run(directory, "reference.py"))
        self.assertEqual(run(directory, "reference.py").count("skip"), 3)
        (directory / "work/totals.csv").write_text("bad\n", encoding="utf-8")
        self.assertIn("extract skip\ntransform done\npublish done", run(directory, "reference.py"))
        run(directory, "validate.py")
        with (directory / "input/charges.csv").open("a", encoding="utf-8") as stream:
            stream.write("E02,B01,51\n")
        self.assertIn("Conflicting charges", run(directory, "reference.py", fails=True))
        self.assertTrue((directory / "work/history.jsonl").exists())

    def test_capstone(self):
        folder = self.unpack("10")
        run(folder, "-m", "unittest", "test_reference")
        run(folder, "reference.py")
        run(folder, "reference.py")
        run(folder, "validate.py")
        audit = rows(folder / "output/audit.csv")
        self.assertEqual(len(audit), 7)
        for row in audit:
            values = {k: int(v) for k, v in row.items() if k != "entity"}
            self.assertEqual(values["read"], values["rejected"] + values["historical"] + values["current"])
            self.assertEqual(values["current"] - values["previous"], values["add"] - values["delete"])


if __name__ == "__main__":
    unittest.main()
