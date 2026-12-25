# Mapping and acceptance criteria

Read customers.csv in file order. Preserve customer_id. Collapse internal whitespace in name and city. Title-case names, use UNKNOWN for blank cities, strip and lowercase email. Remove spaces and hyphens from mobile, then remove one leading +91. Send cleaned records to accepted.csv and untouched failures plus a reason to rejected.csv.

## Validation and ordering

Reject in order with NAME for a blank cleaned name, MOBILE unless there are ten ASCII digits starting with 6–9, or EMAIL for an invalid nonblank address. The exercise email rule allows one @, no whitespace, a nonempty local part and at least two nonempty dot-separated domain labels. This is a simplified feed contract. A blank email is allowed. Every source record must appear exactly once.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- customers.csv — customer_id, name, mobile, email, city

## Required result layouts

- accepted.csv — customer_id, name, mobile, email, city
- rejected.csv — customer_id, name, mobile, email, city, reason

