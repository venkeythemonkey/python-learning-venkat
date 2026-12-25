# Mapping and acceptance criteria

Read batch_*.csv in filename order. Send valid records to invoices.csv with the source filename and amount formatted to two decimal places. Write the filename, one-based CSV record number including the header, first reason and original field list encoded with json.dumps defaults to errors.csv. Write one audit.csv row per file.

## Validation and ordering

The exact header is invoice_id,customer_id,amount,posted. Mark the header OK or INVALID. A bad header rejects every data row as HEADER. Then check WIDTH for wrong field count, KEY for either empty identifier, AMOUNT unless there are ASCII digits optionally followed by a decimal point and one or two digits, then DATE unless the value is a valid YYYY-MM-DD calendar date. Count only data rows. Read must equal accepted plus rejected.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- batch_01.csv — invoice_id, customer_id, amount, posted
- batch_02.csv — invoice_id, customer, amount, posted
- batch_03.csv — invoice_id, customer_id, amount, posted
- batch_04.csv — invoice_id, customer_id, amount, posted

## Required result layouts

- audit.csv — file, header, read, accepted, rejected
- errors.csv — file, row, reason, raw_json
- invoices.csv — file, invoice_id, customer_id, amount, posted

