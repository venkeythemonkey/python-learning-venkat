from collections import Counter, defaultdict
from support import read_rows, write_rows


def group(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["ban"], r["line_id"]].append(r)
    return groups


def values(rows):
    if not rows:
        return ["", ""]
    return ["" if rows[0][name] == "NULL" else rows[0][name] for name in ("plan", "credit")]


def main():
    before = group(read_rows("previous.csv"))
    after = group(read_rows("current.csv"))
    rows, rejects = [], []
    counts = Counter()
    for key in sorted(before.keys() | after.keys()):
        left, right = before.get(key, []), after.get(key, [])
        if "" in key or len(left) > 1 or len(right) > 1:
            reason = "KEY" if "" in key else "DUPLICATE"
            for side, records in (("previous", left), ("current", right)):
                for r in records:
                    rejects.append([side, *r.values(), reason])
                    counts[side] += 1
            continue
        old, new = values(left), values(right)
        if not left:
            change = "ADD"
        elif not right:
            change = "DELETE"
        else:
            change = "KEEP" if old == new else "UPDATE"
        counts[change] += 1
        rows.append([*key, change, *old, *new])
    write_rows("delta.csv", ["ban", "line_id", "operation", "old_plan", "old_credit",
                             "new_plan", "new_credit"], rows)
    write_rows("rejects.csv", ["side", "ban", "line_id", "plan", "credit", "reason"], rejects)
    audit = []
    for side, groups, op in (("previous", before, "DELETE"), ("current", after, "ADD")):
        total = sum(map(len, groups.values()))
        restored = counts[side] + counts[op] + counts["KEEP"] + counts["UPDATE"]
        audit.append([side, total, counts[side], op, counts[op], counts["KEEP"],
                      counts["UPDATE"], total - restored])
    write_rows("balance.csv", ["side", "input", "rejected", "exclusive", "exclusive_count",
                               "keep", "update", "difference"], audit)


if __name__ == "__main__":
    main()
