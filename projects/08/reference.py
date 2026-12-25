"""Evaluate an allowlist of transformations. Treat configuration as data."""
import json
import logging
from pathlib import Path
from support import INPUT, OUTPUT, index, read_rows, write_rows


def transform(row, rule, lookup):
    text = row[rule["from"]].strip()
    op = rule["transform"]
    if rule.get("required") and not text:
        raise ValueError("REQUIRED")
    if op == "integer":
        try:
            result = int(text)
        except ValueError as err:
            raise ValueError("INTEGER") from err
    elif op == "lookup":
        if text not in lookup:
            raise ValueError("LOOKUP")
        result = lookup[text]
    elif op == "title":
        result = " ".join(text.split()).title()
    elif op == "upper":
        result = text.upper()
    else:
        result = text
    if "allowed" in rule and result not in rule["allowed"]:
        raise ValueError("ALLOWED")
    if "min" in rule and result < rule["min"]:
        raise ValueError("MIN")
    return result


def main():
    config = json.loads((INPUT / "config.json").read_text(encoding="utf-8"))
    spec = config["lookup"]
    paths = [config[k] for k in ("source", "target", "reject", "audit")] + [spec["file"]]
    if any(Path(p).name != p or not p.endswith(".csv") for p in paths):
        raise ValueError("Expected CSV filenames without directory components")
    rules = config["fields"]
    targets = [f["to"] for f in rules]
    operations = {"strip", "title", "upper", "integer", "lookup"}
    if len(set(paths)) != len(paths) or len(set(targets)) != len(rules):
        raise ValueError("Duplicate filename or target column")
    if any(f["transform"] not in operations for f in rules):
        raise ValueError("Unrecognised transform")
    OUTPUT.mkdir(exist_ok=True)
    logging.basicConfig(filename=OUTPUT / "pipeline.log", filemode="w", level=logging.INFO)
    lookup = {k: r[spec["value"]] for k, r in index(spec["file"], spec["key"]).items()}
    good, bad = [], []
    for pos, row in enumerate(read_rows(config["source"]), 2):
        values = []
        for rule in rules:
            try:
                values.append(transform(row, rule, lookup))
            except ValueError as error:
                bad.append([pos, rule["from"], error])
                logging.warning("Record %s failed %s", pos, rule["to"])
                break
        else:
            good.append(values)
    write_rows(config["target"], targets, good)
    write_rows(config["reject"], ["row", "field", "reason"], bad)
    write_rows(config["audit"], ["source", "read", "accepted", "rejected"],
               [[config["source"], len(good) + len(bad), len(good), len(bad)]])
    logging.info("Accepted %s, rejected %s", len(good), len(bad))


if __name__ == "__main__":
    main()
