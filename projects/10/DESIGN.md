# Telecom migration design

## Batch boundary

Treat every delivery as a full snapshot. The inputs have a fixed header, UTF-8 encoding and one entity per file. The previous snapshot stores each business key against an array of target attributes. Read those attributes in target column order, excluding the key. Keep numeric identifiers as text. Only amount and quantity columns represent integers.

## Processing order

Load customers before accounts and addresses. Load products before assets. Orders need accounts, and line items need both orders and products. Build a keyed dictionary per accepted target. Membership checks give expected constant-time parent lookups, like a unique-key lookup on the output of an earlier graph. A rejected parent cannot satisfy a child's lookup. Quarantine the child with its own source record number.

## Versions

Each accepted asset snapshot starts a new window. For a given asset, sort by ISO date and use the next start as the exclusive end. Keep a blank end on the final row, including a closed service. For a reporting date D, include a row when start <= D and the end is blank or D < end. Asset history includes all accepted versions. The current target has only the latest version per key. Count superseded versions separately in the audit.

## Reconciliation and release

Verify each equation per entity.

- Input = rejected + historical + current
- Current = ADD + UPDATE + KEEP
- Previous = DELETE + UPDATE + KEEP

A rejected current row can make an old key look deleted. These deltas describe the accepted snapshot only. Never apply deletes directly from a rehearsal. Reconcile rejects, obtain a corrected source, rebuild and recheck. Each file is replaced atomically, but the directory has no multi-file transaction. Use a fresh output directory per run and release it as a unit only after a successful run and sign-off. Review the migration log for each entity. It contains counts and avoids raw personal fields.

## Costs and scaling

The reader streams source records. Building the lookups is linear on average, and deterministic output ordering adds sorting costs of O(n log n). The retained dictionaries, version lists, rejects and delta rows take O(n) space. The reference is designed for a local rehearsal that fits memory. For a larger extract, partition parent and child records by lookup key and reconcile across partitions. Preserve whole asset histories in one partition. Compare elapsed time and peak memory with the tools from project 07.

## Tests

Run `python -m unittest -v test_reference` to check the supplied rule tests. Adapt the imports to exercise your own functions. Add cases for malformed dates, an orphan after a rejected parent and a duplicate asset start date. Verify the full run with `python validate.py`.
