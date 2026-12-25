"""Profile this project's source files before implementing your pipeline."""
import csv
from support import INPUT, OUTPUT, read_rows, write_rows

TARGET_FIELDS = {
    'accounts.csv': ['ban', 'customer_id'],
    'addresses.csv': ['address_id', 'customer_id', 'city'],
    'asset_history.csv': ['asset_id', 'ban', 'product_id', 'valid_from', 'status', 'valid_to'],
    'assets.csv': ['asset_id', 'ban', 'product_id', 'valid_from', 'status'],
    'audit.csv': ['entity', 'read', 'rejected', 'historical', 'current', 'previous', 'add', 'update', 'delete', 'keep'],
    'customers.csv': ['customer_id', 'name'],
    'delta.csv': ['entity', 'key', 'operation'],
    'order_lines.csv': ['line_id', 'order_id', 'product_id', 'quantity'],
    'orders.csv': ['order_id', 'ban', 'ordered'],
    'products.csv': ['product_id', 'label', 'monthly_cents'],
    'rejects.csv': ['entity', 'row', 'key', 'reason'],
}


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
