"""Rehearse a full-snapshot migration. All outputs are staging files for review."""
from collections import Counter, defaultdict
from datetime import date
import json
import logging
from support import INPUT, OUTPUT, read_rows, write_rows

# Insertion order gives the dependency order. The first field is the business key.
SCHEMAS = {
    "customers": ["customer_id", "name"],
    "accounts": ["ban", "customer_id"],
    "addresses": ["address_id", "customer_id", "city"],
    "products": ["product_id", "label", "monthly_cents"],
    "assets": ["asset_id", "ban", "product_id", "valid_from", "status"],
    "orders": ["order_id", "ban", "ordered"],
    "order_lines": ["line_id", "order_id", "product_id", "quantity"],
}
PARENTS = {
    "accounts": {"customer_id": "customers"},
    "addresses": {"customer_id": "customers"},
    "assets": {"ban": "accounts", "product_id": "products"},
    "orders": {"ban": "accounts"},
    "order_lines": {"order_id": "orders", "product_id": "products"},
}


def validate(entity, row, migrated):
    """Return the first reason or a normalised payload, excluding its business key."""
    data = {k: v.strip() for k, v in row.items()}
    if not all(data.values()):
        return "REQUIRED", None
    for key, table in PARENTS.get(entity, {}).items():
        if data[key] not in migrated[table]:
            return "NO_" + key.upper(), None
    if entity == "customers":
        data["name"] = " ".join(data["name"].split()).title()
    for field in ("monthly_cents", "quantity"):
        if field in data:
            number = data[field]
            if not number.isascii() or not number.isdecimal() or (field == "quantity" and int(number) == 0):
                return "NUMBER", None
            data[field] = str(int(number))
    for field in ("valid_from", "ordered"):
        if field in data:
            try:
                if date.fromisoformat(data[field]).isoformat() != data[field]:
                    return "DATE", None
            except ValueError:
                return "DATE", None
    if entity == "assets" and data["status"] not in {"LIVE", "SUSPENDED", "CLOSED"}:
        return "STATUS", None
    return None, [data[name] for name in SCHEMAS[entity][1:]]


def classify(before, after):
    for key in sorted(before.keys() | after.keys()):
        if key not in before:
            operation = "ADD"
        elif key not in after:
            operation = "DELETE"
        elif before[key] != after[key]:
            operation = "UPDATE"
        else:
            operation = "KEEP"
        yield key, operation


def intervals(groups):
    """Use half-open windows. Equal asset/date pairs were rejected upstream."""
    for key in sorted(groups):
        versions = sorted(groups[key], key=lambda payload: payload[2])
        for n, values in enumerate(versions):
            end = versions[n+1][2] if n + 1 < len(versions) else ""
            yield [key, *values, end]


def migrate(entity, migrated, rejects):
    fields = SCHEMAS[entity]
    result, versions = {}, defaultdict(list)
    seen = set()
    read = accepted = 0
    for pos, row in enumerate(read_rows(entity + ".csv"), 2):
        read += 1
        if list(row) != fields or None in row.values():
            raise ValueError(f"Source schema mismatch in {entity} at record {pos}")
        key = row[fields[0]].strip()
        reason, payload = validate(entity, row, migrated)
        identity = (key, row.get("valid_from", "").strip())
        if not reason and identity in seen:
            reason = "DUPLICATE"
        if reason:
            rejects.append([entity, pos, key, reason])
            continue
        seen.add(identity)
        accepted += 1
        if entity == "assets":
            versions[key].append(payload)
        else:
            result[key] = payload
    if entity == "assets":
        # Sorted intervals overwrite earlier snapshots, leaving the latest asset.
        def history():
            for row in intervals(versions):
                result[row[0]] = row[1:-1]
                yield row
        write_rows("asset_history.csv", fields + ["valid_to"], history())
    write_rows(entity + ".csv", fields, ([k, *v] for k, v in sorted(result.items())))
    return result, read, accepted


def main():
    OUTPUT.mkdir(exist_ok=True)
    logging.basicConfig(filename=OUTPUT / "migration.log", filemode="w", level=logging.INFO)
    old = json.loads((INPUT / "previous.json").read_text(encoding="utf-8"))
    migrated, audit, rejects, delta = {}, [], [], []
    for entity in SCHEMAS:
        start = len(rejects)
        latest, total, accepted = migrate(entity, migrated, rejects)
        migrated[entity] = latest
        bad = len(rejects) - start
        counts = Counter()
        for key, action in classify(old[entity], latest):
            delta.append([entity, key, action])
            counts[action] += 1
        historical = accepted - len(latest)
        current = counts["ADD"] + counts["KEEP"] + counts["UPDATE"]
        previous = counts["DELETE"] + counts["KEEP"] + counts["UPDATE"]
        if (bad + accepted != total or current != len(latest) or previous != len(old[entity])
                or historical < 0 or (entity != "assets" and historical)):
            raise RuntimeError(f"Balance error in {entity}")
        audit.append([entity, total, bad, historical, len(latest), len(old[entity]),
                      counts["ADD"], counts["UPDATE"], counts["DELETE"], counts["KEEP"]])
        logging.info("%s input=%d rejects=%d latest=%d", entity, total, bad, len(latest))
    write_rows("audit.csv", ["entity", "read", "rejected", "historical", "current", "previous",
                             "add", "update", "delete", "keep"], audit)
    write_rows("rejects.csv", ["entity", "row", "key", "reason"], rejects)
    write_rows("delta.csv", ["entity", "key", "operation"], delta)
    logging.warning("Staging only. Check rejects before approving any deletions.")


if __name__ == "__main__":
    main()
