# Mapping and acceptance criteria

Drive from accounts.csv in input order. Look up customer_id in customers.csv and address_id in addresses.csv. Index only preferred Y rows from contacts.csv by customer_id. Put the customer ID, BAN, name, street line, city and preferred email in consolidated.csv. Write missing reference keys to unmatched.csv.

## Validation and ordering

The customer and address lookup keys must be unique and there may be at most one preferred contact per customer. A missing customer produces only NO_CUSTOMER and drops that account. Keep the account if address or preferred contact is missing, leaving its fields blank and recording NO_ADDRESS before NO_CONTACT. After the account scan, append NO_ACCOUNT sorted by customer ID with an empty BAN.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- accounts.csv — ban, customer_id, address_id
- addresses.csv — address_id, line, city
- contacts.csv — customer_id, email, preferred
- customers.csv — customer_id, name

## Required result layouts

- consolidated.csv — customer_id, ban, name, line, city, email
- unmatched.csv — ban, reason, key

