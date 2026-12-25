"""A single-writer pipeline with checkpoints bound to input and stage outputs."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from support import INPUT, OUTPUT, ROOT, read_rows, write_rows

WORK = ROOT / "work"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def extract():
    rows = (tuple(r.values()) for r in read_rows("charges.csv"))
    write_rows("raw.csv", ["event_id", "ban", "cents"], rows, WORK)


def transform():
    seen = {}
    totals = Counter()
    for row in read_rows("raw.csv", WORK):
        event, ban, cents = row.values()
        if event in seen:
            if row != seen[event]:
                raise ValueError(f"Conflicting charges for {event}")
            continue
        seen[event] = row
        totals[ban] += int(cents)
    write_rows("totals.csv", ["ban", "cents"], sorted(totals.items()), WORK)


def publish():
    source = list(read_rows("raw.csv", WORK))
    unique = {r["event_id"]: int(r["cents"]) for r in source}
    rows = [(r["ban"], int(r["cents"])) for r in read_rows("totals.csv", WORK)]
    total = sum(amount for _, amount in rows)
    if sum(unique.values()) != total:
        raise ValueError("Charge reconciliation failed")
    write_rows("charges_by_account.csv", ["ban", "cents"], rows)
    write_rows("audit.csv", ["read", "unique", "duplicates", "target_bans", "input_net", "output_net"],
               [[len(source), len(unique), len(source)-len(unique), len(rows), sum(unique.values()), total]])


STAGES = [
    (extract, [WORK / "raw.csv"]),
    (transform, [WORK / "totals.csv"]),
    (publish, [OUTPUT / "charges_by_account.csv", OUTPUT / "audit.csv"]),
]


def record(stage, result):
    event = {"time": datetime.now(timezone.utc).isoformat(), "stage": stage, "result": result}
    print(stage, result)
    with (WORK / "history.jsonl").open("a", encoding="utf-8") as log:
        print(json.dumps(event), file=log)


def checkpoint(state):
    temp = WORK / "checkpoint.part"
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(WORK / "checkpoint.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fail", choices=[fn.__name__ for fn, _ in STAGES])
    options = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    path = WORK / "checkpoint.json"
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fingerprint = digest(INPUT / "charges.csv")
    if state.get("source") != fingerprint:
        state = {"source": fingerprint}
    for i, (run, files) in enumerate(STAGES):
        key = run.__name__
        if key in state and all(f.exists() for f in files) and state[key] == [digest(f) for f in files]:
            record(key, "skip")
            continue
        # Invalidate successors before rerunning any predecessor.
        for downstream, _ in STAGES[i:]:
            state.pop(downstream.__name__, None)
        checkpoint(state)
        try:
            run()
            if options.fail == key:
                raise RuntimeError("Simulated crash before checkpoint")
            state[key] = [digest(f) for f in files]
            checkpoint(state)
        except Exception:
            record(key, "failed")
            raise
        record(key, "done")


if __name__ == "__main__":
    main()
