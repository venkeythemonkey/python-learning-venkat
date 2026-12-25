# Project 10 | Telecom Migration Capstone

Rehearse an end-to-end migration of seven related entities. Build a current snapshot, effective-dated asset history, a reject queue and auditable changes against the previously published snapshot.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Read DESIGN.md. Create a dependency diagram, key definitions and a reject policy. Write tests for missing parents and duplicate business keys.
2. Stream each CSV, index accepted parents and log counts. Keep input record numbers for rejects and use stable target ordering.
3. Construct asset history, then classify ADD, UPDATE, DELETE and KEEP against the previous snapshot. Reconcile every entity and investigate apparent deletes.
4. Run the fixture validator, your unit tests and a repeat run. Profile a larger synthetic batch. Document run order, complexity, failure handling, review gates and a rollback strategy.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
