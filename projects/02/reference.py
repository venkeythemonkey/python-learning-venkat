"""Process files in a deterministic order. Balance each file individually."""
import csv
import json
import re
from datetime import date
from decimal import Decimal
from support import INPUT, write_rows

FIELDS = ["invoice_id", "customer_id", "amount", "posted"]


def validate(values):
    if len(values) != len(FIELDS):
        return "WIDTH"
    invoice, customer, amount, posted = values
    if not invoice or not customer:
        return "KEY"
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", amount):
        return "AMOUNT"
    try:
        if date.fromisoformat(posted).isoformat() != posted:
            return "DATE"
    except ValueError:
        return "DATE"
    return None


def main():
    good, bad, audits = [], [], []
    for path in sorted(INPUT.glob("batch_*.csv")):
        count = accepted = 0
        with path.open(encoding="utf-8", newline="") as src:
            records = csv.reader(src)
            valid_header = next(records, None) == FIELDS
            for line, row in enumerate(records, 2):
                count += 1
                reason = validate(row) if valid_header else "HEADER"
                if reason:
                    bad.append([path.name, line, reason, json.dumps(row)])
                else:
                    accepted += 1
                    row[2] = format(Decimal(row[2]), ".2f")
                    good.append([path.name, *row])
        audits.append([path.name, "OK" if valid_header else "INVALID",
                       count, accepted, count - accepted])
    write_rows("invoices.csv", ["file", *FIELDS], good)
    write_rows("errors.csv", ["file", "row", "reason", "raw_json"], bad)
    write_rows("audit.csv", ["file", "header", "read", "accepted", "rejected"], audits)


if __name__ == "__main__":
    main()
