"""Unit tests for the GlobalMart synthetic customer generator."""
import unittest

from datasets.generators.generate_globalmart_customers import generate_customers


class CustomerGeneratorTests(unittest.TestCase):
    def test_generates_requested_number_of_records(self):
        self.assertEqual(len(generate_customers(7, 42)), 7)

    def test_same_seed_produces_same_records(self):
        self.assertEqual(generate_customers(5, 42), generate_customers(5, 42))

    def test_different_seed_changes_records(self):
        self.assertNotEqual(generate_customers(5, 42), generate_customers(5, 43))

    def test_customer_ids_are_unique(self):
        rows = generate_customers(100, 42)
        ids = [row["customer_id"] for row in rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_rejects_zero_count(self):
        with self.assertRaises(ValueError):
            generate_customers(0, 42)


if __name__ == "__main__":
    unittest.main()
