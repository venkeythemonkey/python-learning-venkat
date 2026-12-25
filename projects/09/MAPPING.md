# Mapping and acceptance criteria

Extract charges.csv to work/raw.csv, transform to work/totals.csv and publish output/charges_by_account.csv sorted by BAN. Write output/audit.csv with source rows, unique event count, duplicates, target BAN count and reconciled cents. Save stage metadata in work/checkpoint.json and append UTC execution history to work/history.jsonl.

## Validation and ordering

One writer owns this job. Count identical event IDs once and fail conflicting copies. Store a SHA-256 file digest for input and each completed stage output. If the input changes, rerun all stages. Rerun any stage whose output is missing or changed and invalidate later stages. Commit checkpoints only after success by replacing a temporary file. Replace stage outputs on retry. Reconcile the sum over unique event IDs to the target sum.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- charges.csv — event_id, ban, cents

## Required result layouts

- audit.csv — read, unique, duplicates, target_bans, input_net, output_net
- charges_by_account.csv — ban, cents

