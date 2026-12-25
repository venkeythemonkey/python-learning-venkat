# Mapping and acceptance criteria

Read versions.csv by BAN and numeric VERSION_ID. Carry BAN, VERSION_ID, ORDER_ID and the current MSISDN into events.csv. Keep MSISDN, IMSI and SIM_SERIAL as text. Classify using the previous accepted state for that BAN. Write unsupported transitions to rejects.csv with INVALID_TRANSITION.

## Validation and ordering

First ACTIVE snapshot with ADD gives NEW_CONNECTION and with PORT_IN gives PORT_IN. PORT_OUT from ACTIVE to CLOSED gives only PORT_OUT. For STATE, ACTIVE to CLOSED gives DISCONNECTION, CLOSED to ACTIVE gives RECONNECTION, ACTIVE to SUSPENDED gives SUSPEND and SUSPENDED to ACTIVE gives RESUME. For MODIFY while ACTIVE on both sides, emit SIM_SWAP if IMSI or SIM_SERIAL changed, NUMBER_CHANGE if MSISDN changed, then UPGRADE if numeric TIER increased. Emit all applicable codes in that order, or NO_EVENT if none apply. Reject all other combinations. BAN and VERSION_ID pairs are unique.

Read and write UTF-8 comma-delimited data with a single header and standard CSV quoting. Retain input order unless a sort or grouping rule is given. Preserve identifiers as text. File record numbers start at 1 for the header. The sample files in expected/ specify exact values and row ordering. Do not use them as transformation inputs.

## Source layouts

- versions.csv — BAN, MSISDN, IMSI, SIM_SERIAL, ORDER_ID, ACTION_TYPE, VERSION_ID, STATE, TIER

## Required result layouts

- events.csv — BAN, VERSION_ID, ORDER_ID, MSISDN, EVENT
- rejects.csv — BAN, VERSION_ID, ORDER_ID, REASON

