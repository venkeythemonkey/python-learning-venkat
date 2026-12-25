# Mapping and acceptance criteria

Read usage.csv with event_id, region and units. Write one usage_totals.csv row per region with its row count and integer sum of units, sorted by region. The generator uses zero-based n, event_id = n + 1, region = R followed by n modulo 4 and units = (17 × n) modulo 997.

## Validation and ordering

Never load the complete file into memory. Retain only per-region totals and at most a bounded chunk. Reject chunk sizes below one. Both implementations must produce identical outputs including the final partial chunk. Measure elapsed time with perf_counter and peak traced Python allocations with tracemalloc. These measurements depend on the machine and exclude file generation.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- usage.csv — event_id, region, units

## Required result layouts

- usage_totals.csv — region, events, units

