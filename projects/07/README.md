# Project 07 | Large File Processing

Compare streaming and chunk-based aggregation using the same synthetic usage feed. Verify the 23-row sample first, then generate and process two million records locally.

## Getting started

All records are synthetic. Do not contact any phone number or email. Use CPython 3.11 or later and the standard library. Extract the ZIP first. Open a terminal in the directory containing this README. Use python3 on Linux or py -3 on Windows if python is unavailable.

1. Read MAPPING.md. Inspect input/ and the sample result files in expected/.
2. Run python starter.py to profile the files. Modify starter.py to produce your own results under output/. You can use the helpers in support.py or write your own.
3. Run python starter.py again and then python validate.py. The validator reads your output files. It reports the first mismatched row in each CSV. It ignores newline style and CSV quoting differences.
4. Complete the extra checks below. The validator checks the supplied fixture only. It cannot measure your design quality, performance or handling of unseen input.
5. Read reference.py when ready. Run python reference.py in a separate extracted copy if you want to compare behavior. The reference writes to output/ and replaces existing result files.
6. Return to the Academy and record your progress manually.

## Build and verify

1. Write a generator over the sample file. Count and sum by region in one pass. Compare to the expected CSV.
2. Build a second implementation with itertools.islice and a configurable chunk size. Test a size of 7 to exercise the partial final chunk.
3. Run python generate.py --rows 2000000 and process stress/usage.csv with both implementations. Keep stress results outside output/.
4. Compare at least two chunk sizes. Record counts, totals, elapsed time and peak memory, and explain your choice. The supplied reference accepts --stress --chunk 1000.

## Your handover

Keep the program, a passing validation run and a short note explaining a tradeoff, an edge case and your reconciliation checks. Store these files locally alongside a backup of your notes.

## Stress run

Use a fresh folder with space for a generated CSV of about 33 MB. Run python generate.py --rows 2000000. The file is generated locally. Compare the two processing methods on the same input and verify 500000 events per region. For the full 2000000 events the combined unit total is 995993637. No performance threshold is imposed because machines differ.
