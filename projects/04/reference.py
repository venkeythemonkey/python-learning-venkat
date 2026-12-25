from support import read_rows, write_rows, index


def main():
    orders = index("orders.csv", "order_id")
    labels = index("products.csv", "product_id")
    status = index("status.csv", "status_id")
    reasons = index("reasons.csv", "reason_id")
    plans = {(r["product_id"], r["product_version"]): r["plan"]
             for r in read_rows("product_versions.csv")}
    history, bad = [], []
    previous = {}
    actions = sorted(read_rows("actions.csv"), key=lambda r: (r["order_id"], int(r["version"])))
    for a in actions:
        oid, version, action, changed, sid, rid, pv = a.values()
        order = orders[oid]
        product = order["product_id"]
        if (product, pv) not in plans:
            bad.append([oid, version, "NO_PLAN"])
            continue
        plan = plans[product, pv]
        old_version, old_plan = previous.get(oid, ("", ""))
        history.append([oid, order["customer_id"], changed, old_version, version, action,
                        labels[product]["label"], old_plan, plan, status[sid]["status"],
                        reasons[rid]["reason"]])
        previous[oid] = version, plan
    write_rows("history.csv", ["order_id", "customer_id", "changed", "previous_version",
                              "version", "action", "product", "previous_plan", "plan",
                              "status", "reason"], history)
    write_rows("rejects.csv", ["order_id", "version", "reason"], bad)


if __name__ == "__main__":
    main()
