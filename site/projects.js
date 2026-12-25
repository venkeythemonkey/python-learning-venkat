const projects = [
  {
    "id": "01",
    "title": "Customer Data Cleansing",
    "brief": "A billing feed has mixed casing, extra spaces and incomplete contact details. Build a first-error reject flow that never loses the original text. Start here once you can use strings, functions and CSV files.",
    "mapping": "Read customers.csv in file order. Preserve customer_id. Collapse internal whitespace in name and city. Title-case names, use UNKNOWN for blank cities, strip and lowercase email. Remove spaces and hyphens from mobile, then remove one leading +91. Send cleaned records to accepted.csv and untouched failures plus a reason to rejected.csv.",
    "rules": "Reject in order with NAME for a blank cleaned name, MOBILE unless there are ten ASCII digits starting with 6–9, or EMAIL for an invalid nonblank address. The exercise email rule allows one @, no whitespace, a nonempty local part and at least two nonempty dot-separated domain labels. This is a simplified feed contract. A blank email is allowed. Every source record must appear exactly once.",
    "steps": [
      "Read the quoted comma in C006 as part of the name. Sketch the cleaned values for C001 and C005.",
      "Write a pure cleaner that returns either transformed fields or one reason code. Retain the raw fields separately.",
      "Write both CSV files, preserving source order within each output, and reconcile their combined count.",
      "Explain why title case could damage a real person's preferred spelling. Propose a way to keep their original display name."
    ]
  },
  {
    "id": "02",
    "title": "CSV File Processing Framework",
    "brief": "Four daily invoice extracts include a changed header, invalid payments, a malformed row and a file with only a header. Decide which errors affect the whole file and which affect a single record.",
    "mapping": "Read batch_*.csv in filename order. Send valid records to invoices.csv with the source filename and amount formatted to two decimal places. Write the filename, one-based CSV record number including the header, first reason and original field list encoded with json.dumps defaults to errors.csv. Write one audit.csv row per file.",
    "rules": "The exact header is invoice_id,customer_id,amount,posted. Mark the header OK or INVALID. A bad header rejects every data row as HEADER. Then check WIDTH for wrong field count, KEY for either empty identifier, AMOUNT unless there are ASCII digits optionally followed by a decimal point and one or two digits, then DATE unless the value is a valid YYYY-MM-DD calendar date. Count only data rows. Read must equal accepted plus rejected.",
    "steps": [
      "Discover each file with pathlib, compare the header and initialise fresh counters even for empty batches.",
      "Parse with csv.reader so a missing field is distinguishable from an empty field. Check the textual amount before converting it with Decimal.",
      "Route each row, then append its file audit and reconcile the full batch.",
      "Test a header-only file and a valid leap day before trying your validator."
    ]
  },
  {
    "id": "03",
    "title": "Customer and Billing Account Enrichment",
    "brief": "Create a billing export with one output row per account whose customer exists. A customer can hold several accounts. Preserve unmatched records in a separate investigation queue.",
    "mapping": "Drive from accounts.csv in input order. Look up customer_id in customers.csv and address_id in addresses.csv. Index only preferred Y rows from contacts.csv by customer_id. Put the customer ID, BAN, name, street line, city and preferred email in consolidated.csv. Write missing reference keys to unmatched.csv.",
    "rules": "The customer and address lookup keys must be unique and there may be at most one preferred contact per customer. A missing customer produces only NO_CUSTOMER and drops that account. Keep the account if address or preferred contact is missing, leaving its fields blank and recording NO_ADDRESS before NO_CONTACT. After the account scan, append NO_ACCOUNT sorted by customer ID with an empty BAN.",
    "steps": [
      "Draw the cardinality of each lookup and identify the record that determines output volume.",
      "Build dictionaries for the three dimensions. Track which customer IDs actually have accounts.",
      "Emit missing references without allowing a one-to-many contact match to duplicate any account.",
      "Check that both C01 accounts survive and that the contact record for C03 cannot create a billing account."
    ]
  },
  {
    "id": "04",
    "title": "Order History Processing",
    "brief": "Reconstruct order history from unordered actions. An order version and a product version are separate numbers. Recover the previous accepted state even when version IDs have gaps.",
    "mapping": "Resolve actions.csv against orders.csv by order_id. Join products.csv by product_id, product_versions.csv by product_id plus product_version, status.csv by status_id and reasons.csv by reason_id. Write history.csv with the previous and current version and plan, enriched with customer, action, product label, status and reason.",
    "rules": "Input order, product, status and reason references are guaranteed unique and present. Sort by order_id then numeric version. Reject unknown plan pairs to rejects.csv as NO_PLAN. Previous means the last accepted version of the same order. Leave its fields empty for the first accepted action. A cancellation still belongs to history.",
    "steps": [
      "Build lookup indexes and manually resolve the product plan for O01 version 3.",
      "Sort actions numerically within an order. Verify that 10 follows 3.",
      "Produce accepted history and rejects. Update the previous-state lookup only after a successful join.",
      "Reconcile action volume and explain why subtracting one from version does not work."
    ]
  },
  {
    "id": "05",
    "title": "Telecom Event Identification",
    "brief": "Convert snapshots into business events for a fictional operator. Each BAN represents exactly one service in this data model. A single order may explain several events.",
    "mapping": "Read versions.csv by BAN and numeric VERSION_ID. Carry BAN, VERSION_ID, ORDER_ID and the current MSISDN into events.csv. Keep MSISDN, IMSI and SIM_SERIAL as text. Classify using the previous accepted state for that BAN. Write unsupported transitions to rejects.csv with INVALID_TRANSITION.",
    "rules": "First ACTIVE snapshot with ADD gives NEW_CONNECTION and with PORT_IN gives PORT_IN. PORT_OUT from ACTIVE to CLOSED gives only PORT_OUT. For STATE, ACTIVE to CLOSED gives DISCONNECTION, CLOSED to ACTIVE gives RECONNECTION, ACTIVE to SUSPENDED gives SUSPEND and SUSPENDED to ACTIVE gives RESUME. For MODIFY while ACTIVE on both sides, emit SIM_SWAP if IMSI or SIM_SERIAL changed, NUMBER_CHANGE if MSISDN changed, then UPGRADE if numeric TIER increased. Emit all applicable codes in that order, or NO_EVENT if none apply. Reject all other combinations. BAN and VERSION_ID pairs are unique.",
    "steps": [
      "Sketch the allowed state transitions and choose a dedicated function to compare two snapshots.",
      "Partition by BAN and sort versions numerically. Treat the first observation separately.",
      "Emit a list of matching events, preserving the given priority, and retain state only for valid snapshots.",
      "Verify ten event types plus NO_EVENT. Reconcile unique source version keys with accepted and rejected keys rather than comparing event counts."
    ]
  },
  {
    "id": "06",
    "title": "Delta Processing Framework",
    "brief": "Build a composite-key snapshot comparison with explicit null and duplicate policies. The review team needs evidence that an ambiguous input cannot trigger an incorrect delete.",
    "mapping": "Group previous.csv and current.csv by the pair ban and line_id. Walk their sorted key union. Output delta.csv with operation and old and new payloads. For rejects.csv retain the raw source fields and side. Write two balance.csv rows, previous first, then current.",
    "rules": "A blank key component rejects the group as KEY. If either side has a repeated key, quarantine every occurrence on both sides as DUPLICATE. Within a key, emit previous then current in source order. Treat the literal NULL and an empty payload field as equal and render both as blank. Zero remains distinct. Missing previous gives ADD, missing current DELETE, equal payloads KEEP, otherwise UPDATE. Missing sides have blank payloads. On each side subtract rejected, exclusive rows, KEEP and UPDATE from input to yield difference zero. The exclusive operations are DELETE for previous and ADD for current.",
    "steps": [
      "Count raw keys before constructing a unique lookup to avoid losing duplicate rows.",
      "Quarantine missing and ambiguous keys, including the unique counterpart.",
      "Compare normalised payloads without changing the raw reject values.",
      "Reconcile both snapshots independently. Explain how an empty credit differs from zero in the B05 example."
    ]
  },
  {
    "id": "07",
    "title": "Large File Processing",
    "brief": "Compare streaming and chunk-based aggregation using the same synthetic usage feed. Verify the 23-row sample first, then generate and process two million records locally.",
    "mapping": "Read usage.csv with event_id, region and units. Write one usage_totals.csv row per region with its row count and integer sum of units, sorted by region. The generator uses zero-based n, event_id = n + 1, region = R followed by n modulo 4 and units = (17 × n) modulo 997.",
    "rules": "Never load the complete file into memory. Retain only per-region totals and at most a bounded chunk. Reject chunk sizes below one. Both implementations must produce identical outputs including the final partial chunk. Measure elapsed time with perf_counter and peak traced Python allocations with tracemalloc. These measurements depend on the machine and exclude file generation.",
    "steps": [
      "Write a generator over the sample file. Count and sum by region in one pass. Compare to the expected CSV.",
      "Build a second implementation with itertools.islice and a configurable chunk size. Test a size of 7 to exercise the partial final chunk.",
      "Run python generate.py --rows 2000000 and process stress/usage.csv with both implementations. Keep stress results outside output/.",
      "Compare at least two chunk sizes. Record counts, totals, elapsed time and peak memory, and explain your choice. The supplied reference accepts --stress --chunk 1000."
    ]
  },
  {
    "id": "08",
    "title": "Configuration-Driven ETL Framework",
    "brief": "Move feed-specific logic into JSON so the same runner can map a second subscriber extract. Use a small allowlist of operations and log outcomes without personal fields.",
    "mapping": "Read input/config.json. Resolve source and lookup filenames relative to input/ and target, reject and audit relative to output/. The fields array maps from source to target in declaration order. The lookup uses its configured key and value columns. Reject rows contain the one-based record number including the header, failing source field and reason. Log to output/pipeline.log.",
    "rules": "Require unique plain CSV filenames, unique target names and known transforms. Strip input before checking required. Use strip for trimmed text, title for collapsed title case, upper for capitals, lookup for dictionary enrichment and integer for int conversion. Apply allowed and min after conversion. Reject on the first failed rule as REQUIRED, LOOKUP, INTEGER, ALLOWED or MIN. Missing setup columns and duplicate lookup keys fail the job. The audit must count each source row once.",
    "steps": [
      "Read the configuration and validate the operation names and paths before writing output.",
      "Implement transformations without evaluating configuration as Python. Validate each configured column in order.",
      "Route accepted and rejected rows. Log failures and final counts. Validate the default run.",
      "In a copy change the minimum tenure and target field order without changing Python. Predict and then check which records move."
    ]
  },
  {
    "id": "09",
    "title": "Restartable ETL Pipeline",
    "brief": "A crash after writing a stage but before saving its checkpoint must be recoverable. Build an extract, transform and publish job that can resume without duplicating any charge.",
    "mapping": "Extract charges.csv to work/raw.csv, transform to work/totals.csv and publish output/charges_by_account.csv sorted by BAN. Write output/audit.csv with source rows, unique event count, duplicates, target BAN count and reconciled cents. Save stage metadata in work/checkpoint.json and append UTC execution history to work/history.jsonl.",
    "rules": "One writer owns this job. Count identical event IDs once and fail conflicting copies. Store a SHA-256 file digest for input and each completed stage output. If the input changes, rerun all stages. Rerun any stage whose output is missing or changed and invalidate later stages. Commit checkpoints only after success by replacing a temporary file. Replace stage outputs on retry. Reconcile the sum over unique event IDs to the target sum.",
    "steps": [
      "Separate the three stages and make repeated writes safe. Record each stage as done, failed or skip.",
      "Implement --fail transform after the write and before checkpoint commit. Run it on a fresh working folder and confirm failure.",
      "Rerun without the flag. Extract should skip, transform and publish should finish, and the validator should pass. A third run should skip everything.",
      "In a disposable copy change work/totals.csv and verify that transform and publish rerun. Confirm duplicate prevention using the audit."
    ]
  },
  {
    "id": "10",
    "title": "Telecom Migration Capstone",
    "brief": "Rehearse an end-to-end migration of seven related entities. Build a current snapshot, effective-dated asset history, a reject queue and auditable changes against the previously published snapshot.",
    "mapping": "Process customers, accounts, addresses, products, assets, orders and order_lines in that order. Each target retains the matching CSV column order and is sorted by its first field. Validate customer_id on accounts and addresses, ban and product_id on assets, ban on orders, and order_id then product_id on lines. Compare to previous.json keyed by entity then ID, with non-key fields in target order. Emit asset_history.csv, delta.csv, rejects.csv, audit.csv and migration.log. See DESIGN.md for the release procedure.",
    "rules": "Trim every field. Reject missing values as REQUIRED, then missing parents as NO_ plus uppercase field name. Collapse and title-case customer names. Parse ASCII decimal digits for monthly_cents and quantity, stripping leading zeroes. Allow zero only for price. Reject invalid numbers as NUMBER, invalid YYYY-MM-DD dates as DATE, and asset states outside LIVE, SUSPENDED or CLOSED as STATUS. Keep the first valid key and reject later duplicates as DUPLICATE. For assets use ID plus start date. Use the next date as the exclusive end and retain the latest version per ID. Audit all counts before approving any changes.",
    "steps": [
      "Read DESIGN.md. Create a dependency diagram, key definitions and a reject policy. Write tests for missing parents and duplicate business keys.",
      "Stream each CSV, index accepted parents and log counts. Keep input record numbers for rejects and use stable target ordering.",
      "Construct asset history, then classify ADD, UPDATE, DELETE and KEEP against the previous snapshot. Reconcile every entity and investigate apparent deletes.",
      "Run the fixture validator, your unit tests and a repeat run. Profile a larger synthetic batch. Document run order, complexity, failure handling, review gates and a rollback strategy."
    ]
  }
];
