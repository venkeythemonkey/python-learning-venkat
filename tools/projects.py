"""Build local project downloads. Only use --refresh-expected for reviewed fixture changes."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"
KITS = ROOT / "site" / "kits"
CATALOG = PROJECTS / "catalog.json"


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def packaged_files(folder):
    for file in sorted(folder.rglob("*")):
        if not file.is_file():
            continue
        rel = file.relative_to(folder)
        if len(rel.parts) == 1 and file.name in {
            "support.py", "starter.py", "validate.py", "reference.py", "generate.py",
            "test_reference.py", "README.md", "MAPPING.md", "DESIGN.md"
        }:
            yield rel
        elif rel.parts[0] in {"input", "expected"} and file.suffix in {".csv", ".json"}:
            yield rel


def refresh(folder):
    # Never run arbitrary student files. Copy only the bundled reference and helpers.
    with TemporaryDirectory() as temp:
        clone = Path(temp)
        shutil.copytree(folder / "input", clone / "input")
        for name in ("reference.py", "support.py"):
            shutil.copyfile(folder / name, clone / name)
        subprocess.run([sys.executable, "-B", "reference.py"], cwd=clone, check=True, timeout=30)
        expected = folder / "expected"
        expected.mkdir(exist_ok=True)
        for path in (clone / "output").glob("*.csv"):
            shutil.copyfile(path, expected / path.name)


def fields(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return next(csv.reader(handle))


def documentation(folder, project):
    key, name = project["id"], project["title"]
    steps = "\n".join(f"{n}. {step}" for n, step in enumerate(project["steps"], 1))
    readme = f"""# Project {key} | {name}

{project['brief']}

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

{steps}

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
"""
    sources = sorted((folder / "input").glob("*.csv"))
    outputs = sorted((folder / "expected").glob("*.csv"))
    layouts = []
    for group, files in [("Source layouts", sources), ("Required result layouts", outputs)]:
        layouts.append("## " + group + "\n")
        for path in files:
            layouts.append("- " + path.name + " — " + ", ".join(fields(path)))
        layouts.append("")
    for path in sorted((folder / "input").glob("*.json")):
        layouts.append("Also read " + path.name + " from input/.")
    mapping = f"""# Mapping and acceptance criteria

{project['mapping']}

## Validation and ordering

{project['rules']}

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

""" + "\n".join(layouts) + "\n"
    if key == "10":
        mapping += """
## Capstone checks

For each entity, sort rejected records by input position, history by asset ID then date and deltas by the sorted union of business keys. Visit entities in dependency order. An absent old key gives ADD, an absent new key DELETE, a different payload UPDATE and an equal payload KEEP. Record an empty valid_to on the latest history row. Count only superseded asset versions as historical. Treat source schema mismatches as fatal. See DESIGN.md for the balance equations and review gate.
"""
    if key == "07":
        readme += """
## Stress run

Use a fresh folder with space for a generated CSV of about 33 MB. Run python generate.py --rows 2000000. The file is generated locally. Compare the two processing methods on the same input and verify 500000 events per region. For the full 2000000 events the combined unit total is {total}. No performance threshold is imposed because machines differ.
""".format(total=2_000_000 // 997 * (996 * 997 // 2)
           + sum((17 * n) % 997 for n in range(2_000_000 % 997)))
    write(folder / "README.md", readme)
    write(folder / "MAPPING.md", mapping)
    starter = '''"""Profile this project's source files before implementing your pipeline."""
import csv
from support import INPUT, OUTPUT, read_rows, write_rows

TARGET_FIELDS = {
''' + "".join(f"    {path.name!r}: {fields(path)!r},\n" for path in outputs) + '''}


def profile():
    """Inspect widths without printing the original customer fields."""
    for path in sorted(INPUT.glob("*.csv")):
        with path.open("r", encoding="utf-8", newline="") as source:
            records = csv.reader(source)
            header = next(records, [])
            count = irregular = 0
            for row in records:
                count += 1
                if len(row) != len(header):
                    irregular += 1
            print(path.name, header, "rows", count, "unexpected widths", irregular)


if __name__ == "__main__":
    profile()
    # Add your pipeline here. The helpers accept filenames relative to input/ and output/.
    # read_rows(name) yields dictionaries. write_rows(name, TARGET_FIELDS[name], rows)
    # publishes a sequence of lists in target field order.
'''
    write(folder / "starter.py", starter)


def build(recalculate=False):
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert [p["id"] for p in catalog] == [f"{n:02d}" for n in range(1, 11)]
    KITS.mkdir(exist_ok=True, parents=True)
    for project in catalog:
        key = project["id"]
        folder = PROJECTS / key
        for name in ("support.py", "validate.py"):
            shutil.copyfile(PROJECTS / name, folder / name)
        if recalculate:
            refresh(folder)
        if not list((folder / "expected").glob("*.csv")):
            raise ValueError(f"No expected outputs for project {key}")
        documentation(folder, project)
        with ZipFile(KITS / f"{key}.zip", "w") as archive:
            for rel in packaged_files(folder):
                name = f"project-{key}/{rel.as_posix()}"
                info = ZipInfo(name, (2025, 1, 1, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                archive.writestr(info, (folder / rel).read_bytes(), compress_type=ZIP_DEFLATED)
    write(KITS.parent / "projects.js", "const projects = " + json.dumps(
        catalog, indent=2, ensure_ascii=False) + ";\n")
    print("Packaged", len(catalog), "project kits.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-expected", action="store_true",
                        help="Regenerate fixture outputs using trusted reference code.")
    build(parser.parse_args().refresh_expected)
