"""Interpret snapshots as transitions for one fictional service per BAN."""
from support import read_rows, write_rows


def identify(old, new):
    action, state = new["ACTION_TYPE"], new["STATE"]
    if old is None:
        if state == "ACTIVE":
            return {"ADD": ["NEW_CONNECTION"], "PORT_IN": ["PORT_IN"]}.get(action, [])
        return []
    transition = old["STATE"], state
    if action == "PORT_OUT" and transition == ("ACTIVE", "CLOSED"):
        return ["PORT_OUT"]
    if action == "STATE":
        change = {("ACTIVE", "SUSPENDED"): "SUSPEND",
                  ("SUSPENDED", "ACTIVE"): "RESUME",
                  ("ACTIVE", "CLOSED"): "DISCONNECTION",
                  ("CLOSED", "ACTIVE"): "RECONNECTION"}
        return [change[transition]] if transition in change else []
    if action == "MODIFY" and transition == ("ACTIVE", "ACTIVE"):
        events = []
        if any(old[key] != new[key] for key in ("SIM_SERIAL", "IMSI")):
            events.append("SIM_SWAP")
        if old["MSISDN"] != new["MSISDN"]:
            events.append("NUMBER_CHANGE")
        if int(old["TIER"]) < int(new["TIER"]):
            events.append("UPGRADE")
        return events or ["NO_EVENT"]
    return []


def main():
    events, bad, last = [], [], {}
    rows = sorted(read_rows("versions.csv"), key=lambda r: (r["BAN"], int(r["VERSION_ID"])))
    for row in rows:
        key = row["BAN"]
        fields = [key, row["VERSION_ID"], row["ORDER_ID"]]
        codes = identify(last.get(key), row)
        if codes:
            events.extend([*fields, row["MSISDN"], code] for code in codes)
            last[key] = row
        else:
            bad.append([*fields, "INVALID_TRANSITION"])
    write_rows("events.csv", ["BAN", "VERSION_ID", "ORDER_ID", "MSISDN", "EVENT"], events)
    write_rows("rejects.csv", ["BAN", "VERSION_ID", "ORDER_ID", "REASON"], bad)


if __name__ == "__main__":
    main()
