# Mapping and acceptance criteria

Read input/config.json. Resolve source and lookup filenames relative to input/ and target, reject and audit relative to output/. The fields array maps from source to target in declaration order. The lookup uses its configured key and value columns. Reject rows contain the one-based record number including the header, failing source field and reason. Log to output/pipeline.log.

## Validation and ordering

Require unique plain CSV filenames, unique target names and known transforms. Strip input before checking required. Use strip for trimmed text, title for collapsed title case, upper for capitals, lookup for dictionary enrichment and integer for int conversion. Apply allowed and min after conversion. Reject on the first failed rule as REQUIRED, LOOKUP, INTEGER, ALLOWED or MIN. Missing setup columns and duplicate lookup keys fail the job. The audit must count each source row once.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- plans.csv — code, description
- subscribers.csv — subscriber, full_name, circle, plan_id, age_days

## Required result layouts

- audit.csv — source, read, accepted, rejected
- customers.csv — customer_id, display_name, region, package, tenure
- errors.csv — row, field, reason

Also read config.json from input/.
