# Project 09 | Restartable ETL Pipeline

A crash after writing a stage but before saving its checkpoint must be recoverable. Build an extract, transform and publish job that can resume without duplicating any charge.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Separate the three stages and make repeated writes safe. Record each stage as done, failed or skip.
2. Implement --fail transform after the write and before checkpoint commit. Run it on a fresh working folder and confirm failure.
3. Rerun without the flag. Extract should skip, transform and publish should finish, and the validator should pass. A third run should skip everything.
4. In a disposable copy change work/totals.csv and verify that transform and publish rerun. Confirm duplicate prevention using the audit.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
