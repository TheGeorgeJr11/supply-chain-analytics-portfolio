"""Automated tests for the EOQ calculator."""

import math
import unittest

from eoq_calculator import calculate_eoq


class TestEOQCalculator(unittest.TestCase):

    def test_standard_eoq(self):
        results = calculate_eoq(10000, 500, 20)
        self.assertAlmostEqual(results["eoq"], 707.10678, places=4)

    def test_alternative_eoq(self):
        results = calculate_eoq(20000, 100, 10)
        self.assertAlmostEqual(results["eoq"], 632.45553, places=4)

    def test_orders_per_year(self):
        results = calculate_eoq(10000, 500, 20)
        self.assertAlmostEqual(
            results["orders_per_year"], 14.14214, places=4
        )

    def test_average_inventory(self):
        results = calculate_eoq(10000, 500, 20)
        self.assertAlmostEqual(
            results["average_inventory"], 353.55339, places=4
        )

    def test_equal_ordering_and_holding_costs(self):
        results = calculate_eoq(10000, 500, 20)
        self.assertAlmostEqual(
            results["annual_ordering_cost"],
            results["annual_holding_cost"],
            places=6
        )

    def test_total_cost(self):
        results = calculate_eoq(10000, 500, 20)
        self.assertAlmostEqual(
            results["total_cost"], 14142.13562, places=4
        )

    def test_zero_holding_cost(self):
        with self.assertRaises(ValueError):
            calculate_eoq(10000, 500, 0)

    def test_negative_demand(self):
        with self.assertRaises(ValueError):
            calculate_eoq(-10000, 500, 20)

    def test_zero_ordering_cost(self):
        with self.assertRaises(ValueError):
            calculate_eoq(10000, 0, 20)

    def test_infinite_input(self):
        with self.assertRaises(ValueError):
            calculate_eoq(math.inf, 500, 20)

    def test_nan_input(self):
        with self.assertRaises(ValueError):
            calculate_eoq(math.nan, 500, 20)

    def test_extremely_large_input(self):
        with self.assertRaises(ValueError):
            calculate_eoq(1e308, 1e308, 1)

    def test_extremely_small_input(self):
        with self.assertRaises(ValueError):
            calculate_eoq(1e-300, 1e-300, 1)


if __name__ == "__main__":
    unittest.main()
