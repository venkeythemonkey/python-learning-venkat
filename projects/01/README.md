# Project 01 | Customer Data Cleansing

A billing feed has mixed casing, extra spaces and incomplete contact details. Build a first-error reject flow that never loses the original text. Start here once you can use strings, functions and CSV files.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Read the quoted comma in C006 as part of the name. Sketch the cleaned values for C001 and C005.
2. Write a pure cleaner that returns either transformed fields or one reason code. Retain the raw fields separately.
3. Write both CSV files, preserving source order within each output, and reconcile their combined count.
4. Explain why title case could damage a real person's preferred spelling. Propose a way to keep their original display name.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
