"""Keep raw values for rejects so the producer can investigate the source."""
import re
from support import read_rows, write_rows

FIELDS = ["customer_id", "name", "mobile", "email", "city"]


def clean(row):
    name = " ".join(row["name"].split()).title()
    phone = row["mobile"].replace(" ", "").replace("-", "").removeprefix("+91")
    email = row["email"].strip().lower()
    city = " ".join(row["city"].split()) or "UNKNOWN"
    if not name:
        return None, "NAME"
    if not re.fullmatch(r"[6-9][0-9]{9}", phone):
        return None, "MOBILE"
    if email and not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
        return None, "EMAIL"
    return [row["customer_id"], name, phone, email, city], None


def main():
    good, bad = [], []
    for row in read_rows("customers.csv"):
        values, reason = clean(row)
        if reason:
            bad.append([*row.values(), reason])
        else:
            good.append(values)
    write_rows("accepted.csv", FIELDS, good)
    write_rows("rejected.csv", FIELDS + ["reason"], bad)


if __name__ == "__main__":
    main()
