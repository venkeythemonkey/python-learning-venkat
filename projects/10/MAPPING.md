# Mapping and acceptance criteria

Process customers, accounts, addresses, products, assets, orders and order_lines in that order. Each target retains the matching CSV column order and is sorted by its first field. Validate customer_id on accounts and addresses, ban and product_id on assets, ban on orders, and order_id then product_id on lines. Compare to previous.json keyed by entity then ID, with non-key fields in target order. Emit asset_history.csv, delta.csv, rejects.csv, audit.csv and migration.log. See DESIGN.md for the release procedure.

## Validation and ordering

Trim every field. Reject missing values as REQUIRED, then missing parents as NO_ plus uppercase field name. Collapse and title-case customer names. Parse ASCII decimal digits for monthly_cents and quantity, stripping leading zeroes. Allow zero only for price. Reject invalid numbers as NUMBER, invalid YYYY-MM-DD dates as DATE, and asset states outside LIVE, SUSPENDED or CLOSED as STATUS. Keep the first valid key and reject later duplicates as DUPLICATE. For assets use ID plus start date. Use the next date as the exclusive end and retain the latest version per ID. Audit all counts before approving any changes.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- accounts.csv — ban, customer_id
- addresses.csv — address_id, customer_id, city
- assets.csv — asset_id, ban, product_id, valid_from, status
- customers.csv — customer_id, name
- order_lines.csv — line_id, order_id, product_id, quantity
- orders.csv — order_id, ban, ordered
- products.csv — product_id, label, monthly_cents

## Required result layouts

- accounts.csv — ban, customer_id
- addresses.csv — address_id, customer_id, city
- asset_history.csv — asset_id, ban, product_id, valid_from, status, valid_to
- assets.csv — asset_id, ban, product_id, valid_from, status
- audit.csv — entity, read, rejected, historical, current, previous, add, update, delete, keep
- customers.csv — customer_id, name
- delta.csv — entity, key, operation
- order_lines.csv — line_id, order_id, product_id, quantity
- orders.csv — order_id, ban, ordered
- products.csv — product_id, label, monthly_cents
- rejects.csv — entity, row, key, reason

Also read previous.json from input/.

## Capstone checks

For each entity, sort rejected records by input position, history by asset ID then date and deltas by the sorted union of business keys. Visit entities in dependency order. An absent old key gives ADD, an absent new key DELETE, a different payload UPDATE and an equal payload KEEP. Record an empty valid_to on the latest history row. Count only superseded asset versions as historical. Treat source schema mismatches as fatal. See DESIGN.md for the balance equations and review gate.
