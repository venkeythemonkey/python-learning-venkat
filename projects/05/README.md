# Project 05 | Telecom Event Identification

Convert snapshots into business events for a fictional operator. Each BAN represents exactly one service in this data model. A single order may explain several events.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Sketch the allowed state transitions and choose a dedicated function to compare two snapshots.
2. Partition by BAN and sort versions numerically. Treat the first observation separately.
3. Emit a list of matching events, preserving the given priority, and retain state only for valid snapshots.
4. Verify ten event types plus NO_EVENT. Reconcile unique source version keys with accepted and rejected keys rather than comparing event counts.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.
