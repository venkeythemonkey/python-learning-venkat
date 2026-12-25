# Mapping and acceptance criteria

Group previous.csv and current.csv by the pair ban and line_id. Walk their sorted key union. Output delta.csv with operation and old and new payloads. For rejects.csv retain the raw source fields and side. Write two balance.csv rows, previous first, then current.

## Validation and ordering

A blank key component rejects the group as KEY. If either side has a repeated key, quarantine every occurrence on both sides as DUPLICATE. Within a key, emit previous then current in source order. Treat the literal NULL and an empty payload field as equal and render both as blank. Zero remains distinct. Missing previous gives ADD, missing current DELETE, equal payloads KEEP, otherwise UPDATE. Missing sides have blank payloads. On each side subtract rejected, exclusive rows, KEEP and UPDATE from input to yield difference zero. The exclusive operations are DELETE for previous and ADD for current.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- current.csv — ban, line_id, plan, credit
- previous.csv — ban, line_id, plan, credit

## Required result layouts

- balance.csv — side, input, rejected, exclusive, exclusive_count, keep, update, difference
- delta.csv — ban, line_id, operation, old_plan, old_credit, new_plan, new_credit
- rejects.csv — side, ban, line_id, plan, credit, reason

