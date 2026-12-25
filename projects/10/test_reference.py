import unittest
from reference import classify, intervals, validate


class MigrationRules(unittest.TestCase):
    def test_delta(self):
        before = {"A": [1], "B": [2], "D": [4]}
        after = {"A": [1], "B": [3], "C": [4]}
        self.assertEqual(dict(classify(before, after)),
                         {"A": "KEEP", "B": "UPDATE", "C": "ADD", "D": "DELETE"})

    def test_effective_dates(self):
        groups = {"a": [["b", "p", "2025-03-01", "LIVE"], ["b", "p", "2025-01-01", "LIVE"]]}
        first, second = intervals(groups)
        self.assertEqual(first[-1], second[3])
        self.assertEqual(second[-1], "")

    def test_orphan(self):
        reason, _ = validate("accounts", {"ban": "B", "customer_id": "C"}, {"customers": {}})
        self.assertEqual(reason, "NO_CUSTOMER_ID")

    def test_zero_quantity(self):
        row = {"line_id": "L", "order_id": "O", "product_id": "P", "quantity": "0"}
        reason, _ = validate("order_lines", row, {"orders": {"O": []}, "products": {"P": []}})
        self.assertEqual(reason, "NUMBER")


if __name__ == "__main__":
    unittest.main()
