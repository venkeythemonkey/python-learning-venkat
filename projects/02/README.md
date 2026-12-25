# Project 02 | CSV File Processing Framework

Four daily invoice extracts include a changed header, invalid payments, a malformed row and a file with only a header. Decide which errors affect the whole file and which affect a single record.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Discover each file with pathlib, compare the header and initialise fresh counters even for empty batches.
2. Parse with csv.reader so a missing field is distinguishable from an empty field. Check the textual amount before converting it with Decimal.
3. Route each row, then append its file audit and reconcile the full batch.
4. Test a header-only file and a valid leap day before trying your validator.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
