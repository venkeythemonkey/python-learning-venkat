"""Drive from accounts so two accounts belonging to one customer survive."""
from support import read_rows, write_rows, index


def main():
    customers = index("customers.csv", "customer_id")
    addresses = index("addresses.csv", "address_id")
    email = {}
    for contact in read_rows("contacts.csv"):
        if contact["preferred"] == "Y":
            key = contact["customer_id"]
            if key in email:
                raise ValueError(f"Multiple preferred contacts for {key}")
            email[key] = contact["email"]
    served = set()
    results, gaps = [], []
    for account in read_rows("accounts.csv"):
        ban, key, address = account.values()
        if key not in customers:
            gaps.append([ban, "NO_CUSTOMER", key])
            continue
        served.add(key)
        location = addresses.get(address, {})
        if not location:
            gaps.append([ban, "NO_ADDRESS", address])
        if key not in email:
            gaps.append([ban, "NO_CONTACT", key])
        results.append([key, ban, customers[key]["name"], location.get("line", ""),
                        location.get("city", ""), email.get(key, "")])
    for key in sorted(customers.keys() - served):
        gaps.append(["", "NO_ACCOUNT", key])
    write_rows("consolidated.csv", ["customer_id", "ban", "name", "line", "city", "email"], results)
    write_rows("unmatched.csv", ["ban", "reason", "key"], gaps)


if __name__ == "__main__":
    main()
