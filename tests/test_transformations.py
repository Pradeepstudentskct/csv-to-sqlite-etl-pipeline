import unittest

from etl_pipeline import transform_customers, transform_orders


class TestTransformations(unittest.TestCase):
    def test_customer_cleaning_and_deduplication(self):
        raw = [
            {"customer_source_id": "C1", "name": "  Arun  Kumar ", "email": "ARUN@EXAMPLE.COM", "city": ""},
            {"customer_source_id": "C1", "name": "Arun Kumar", "email": "arun@example.com", "city": "Coimbatore"},
            {"customer_source_id": "C2", "name": "", "email": "bad@example.com", "city": "Chennai"},
        ]
        rows, stats = transform_customers(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], ("C1", "Arun Kumar", "arun@example.com", "Unknown"))
        self.assertEqual(stats["duplicates"], 1)
        self.assertEqual(stats["invalid"], 1)

    def test_order_amount_validation(self):
        raw = [
            {"order_source_id": "O1", "customer_source_id": "C1", "order_date": "2026-11-01", "amount": "99.50"},
            {"order_source_id": "O2", "customer_source_id": "C1", "order_date": "2026-11-02", "amount": "bad"},
        ]
        rows, stats = transform_orders(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], 99.50)
        self.assertEqual(stats["invalid"], 1)


if __name__ == "__main__":
    unittest.main()
