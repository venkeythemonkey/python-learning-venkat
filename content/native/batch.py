"""Lessons l0705, l0706 and l1004. Diagnose and audit a file."""
import argparse
import csv
import json
import logging
from pathlib import Path

LOG = logging.getLogger("lab.batch")
DATA = Path(__file__).resolve().parent / "data"


def parse_units(field):
    """A record must contain an integer number of units, including zero."""
    value = int(field)
    if value < 0:
        raise ValueError("negative units")
    return value


def summarize(path):
    seen = accepted = rejected = total = 0
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream)
        if next(rows, []) != ["account", "units"]:
            raise ValueError("missing or unexpected header")
        for number, row in enumerate(rows, start=2):
            seen += 1
            try:
                if len(row) != 2 or not row[0].strip():
                    raise ValueError("invalid columns or blank account")
                units = parse_units(row[1])
            except ValueError:
                # Do not put identifiers or raw record contents in the log.
                rejected += 1
                LOG.warning("record=%d action=reject", number)
                continue
            accepted += 1
            total += units
            LOG.debug("record=%d running_total=%d", number, total)
    if seen != accepted + rejected:
        raise RuntimeError("unreconciled input")
    LOG.info("records=%d accepted=%d rejected=%d", seen, accepted, rejected)
    return dict(seen=seen, accepted=accepted, rejected=rejected, units=total)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=DATA / "january.csv")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--strict", action="store_true",
                        help="return exit code 2 on any rejected record")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO,
                        format="%(levelname)s %(message)s")
    try:
        result = summarize(args.source)
    except (ValueError, OSError, csv.Error) as exc:
        LOG.error("cannot process input: %s", exc)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 2 if args.strict and result["rejected"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
