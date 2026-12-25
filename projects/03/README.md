# Project 03 | Customer and Billing Account Enrichment

Create a billing export with one output row per account whose customer exists. A customer can hold several accounts. Preserve unmatched records in a separate investigation queue.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Draw the cardinality of each lookup and identify the record that determines output volume.
2. Build dictionaries for the three dimensions. Track which customer IDs actually have accounts.
3. Emit missing references without allowing a one-to-many contact match to duplicate any account.
4. Check that both C01 accounts survive and that the contact record for C03 cannot create a billing account.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
