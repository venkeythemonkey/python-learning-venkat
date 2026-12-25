# Mapping and acceptance criteria

Resolve actions.csv against orders.csv by order_id. Join products.csv by product_id, product_versions.csv by product_id plus product_version, status.csv by status_id and reasons.csv by reason_id. Write history.csv with the previous and current version and plan, enriched with customer, action, product label, status and reason.

## Validation and ordering

Input order, product, status and reason references are guaranteed unique and present. Sort by order_id then numeric version. Reject unknown plan pairs to rejects.csv as NO_PLAN. Previous means the last accepted version of the same order. Leave its fields empty for the first accepted action. A cancellation still belongs to history.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- actions.csv — order_id, version, action, changed, status_id, reason_id, product_version
- orders.csv — order_id, customer_id, product_id
- product_versions.csv — product_id, product_version, plan
- products.csv — product_id, label
- reasons.csv — reason_id, reason
- status.csv — status_id, status

## Required result layouts

- history.csv — order_id, customer_id, changed, previous_version, version, action, product, previous_plan, plan, status, reason
- rejects.csv — order_id, version, reason

