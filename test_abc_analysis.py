"""Automated tests for ABC inventory analysis."""

import math
import tempfile
import unittest
from pathlib import Path

from abc_analysis import calculate_abc_analysis, load_products


class TestABCAnalysis(unittest.TestCase):

    def setUp(self):
        self.products = [
            self.product("P001", 1000, 50),
            self.product("P002", 600, 50),
            self.product("P003", 500, 20),
            self.product("P004", 1000, 5),
            self.product("P005", 500, 10),
        ]

    @staticmethod
    def product(product_id, demand, cost):
        return {
            "product_id": product_id,
            "product_name": f"Product {product_id}",
            "annual_demand": demand,
            "unit_cost": cost,
        }

    def test_annual_consumption_value(self):
        results = calculate_abc_analysis(self.products)
        self.assertAlmostEqual(results[0]["annual_value"], 50000)

    def test_total_annual_value(self):
        results = calculate_abc_analysis(self.products)
        total = sum(item["annual_value"] for item in results)
        self.assertAlmostEqual(total, 100000)

    def test_product_sorting(self):
        results = calculate_abc_analysis(
            list(reversed(self.products))
        )
        self.assertEqual(
            [item["product_id"] for item in results],
            ["P001", "P002", "P003", "P004", "P005"]
        )

    def test_value_percentage(self):
        results = calculate_abc_analysis(self.products)
        self.assertAlmostEqual(results[0]["percentage"], 50)

    def test_total_percentage(self):
        results = calculate_abc_analysis(self.products)
        total = sum(item["percentage"] for item in results)
        self.assertAlmostEqual(total, 100)

    def test_cumulative_percentage(self):
        results = calculate_abc_analysis(self.products)

        for item, expected in zip(
            results, [50, 80, 90, 95, 100]
        ):
            self.assertAlmostEqual(
                item["cumulative_percentage"], expected
            )

    def test_abc_classification(self):
        results = calculate_abc_analysis(self.products)
        self.assertEqual(
            [item["category"] for item in results],
            ["A", "A", "B", "B", "C"]
        )

    def test_threshold_crossing(self):
        products = [
            self.product("P001", 90, 1),
            self.product("P002", 10, 1),
        ]

        results = calculate_abc_analysis(products)

        self.assertEqual(
            [item["category"] for item in results],
            ["A", "B"]
        )

    def test_single_product(self):
        results = calculate_abc_analysis([
            self.product("P001", 100, 10)
        ])

        self.assertEqual(results[0]["category"], "A")
        self.assertAlmostEqual(results[0]["percentage"], 100)

    def test_zero_demand(self):
        products = self.products + [
            self.product("P006", 0, 10)
        ]

        results = calculate_abc_analysis(products)

        self.assertEqual(results[-1]["annual_value"], 0)
        self.assertEqual(results[-1]["category"], "C")

    def test_zero_unit_cost(self):
        products = self.products + [
            self.product("P006", 100, 0)
        ]

        results = calculate_abc_analysis(products)

        self.assertEqual(results[-1]["annual_value"], 0)
        self.assertEqual(results[-1]["category"], "C")

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([])

    def test_zero_total_value(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", 0, 10)
            ])

    def test_duplicate_product_id(self):
        products = self.products + [
            self.product("P001", 100, 10)
        ]

        with self.assertRaises(ValueError):
            calculate_abc_analysis(products)

    def test_empty_product_id(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("", 100, 10)
            ])

    def test_empty_product_name(self):
        product = self.product("P001", 100, 10)
        product["product_name"] = ""

        with self.assertRaises(ValueError):
            calculate_abc_analysis([product])

    def test_negative_demand(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", -100, 10)
            ])

    def test_negative_unit_cost(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", 100, -10)
            ])

    def test_non_numeric_input(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", "invalid", 10)
            ])

    def test_infinite_input(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", math.inf, 10)
            ])

    def test_nan_input(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", 100, math.nan)
            ])

    def test_extremely_large_input(self):
        with self.assertRaises(ValueError):
            calculate_abc_analysis([
                self.product("P001", 1e308, 1e308)
            ])

    def test_valid_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.csv"

            path.write_text(
                "product_id,product_name,annual_demand,unit_cost\n"
                "P001,Sample Product,100,10\n",
                encoding="utf-8"
            )

            products = load_products(path)
            results = calculate_abc_analysis(products)

            self.assertEqual(len(products), 1)
            self.assertEqual(results[0]["annual_value"], 1000)

    def test_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"

            path.write_text(
                "product_id,product_name\n"
                "P001,Sample Product\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                load_products(path)

    def test_missing_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_products(path)


if __name__ == "__main__":
    unittest.main()