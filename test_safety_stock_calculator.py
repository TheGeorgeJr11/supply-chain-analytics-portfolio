"""Automated tests for the safety stock calculator."""

import math
import unittest

from safety_stock_calculator import calculate_safety_stock


class TestSafetyStockCalculator(unittest.TestCase):

    def test_standard_safety_stock(self):
        result = calculate_safety_stock(100, 20, 5, 95)
        self.assertAlmostEqual(
            result["safety_stock"], 73.56009, places=4
        )

    def test_z_score(self):
        result = calculate_safety_stock(100, 20, 5, 95)
        self.assertAlmostEqual(
            result["z_score"], 1.6448536, places=6
        )

    def test_expected_demand(self):
        result = calculate_safety_stock(100, 20, 5, 95)
        self.assertEqual(result["expected_demand"], 500)

    def test_rounded_safety_stock(self):
        result = calculate_safety_stock(100, 20, 5, 95)
        self.assertEqual(result["recommended_safety_stock"], 74)

    def test_reorder_point(self):
        result = calculate_safety_stock(100, 20, 5, 95)
        self.assertEqual(result["recommended_reorder_point"], 574)

    def test_higher_service_level(self):
        low = calculate_safety_stock(100, 20, 5, 90)
        high = calculate_safety_stock(100, 20, 5, 99)
        self.assertGreater(
            high["safety_stock"], low["safety_stock"]
        )

    def test_longer_lead_time(self):
        short = calculate_safety_stock(100, 20, 5, 95)
        long = calculate_safety_stock(100, 20, 10, 95)
        self.assertGreater(
            long["safety_stock"], short["safety_stock"]
        )

    def test_zero_demand_variability(self):
        result = calculate_safety_stock(100, 0, 5, 95)
        self.assertEqual(result["safety_stock"], 0)
        self.assertEqual(result["recommended_reorder_point"], 500)

    def test_minimum_service_level(self):
        result = calculate_safety_stock(100, 20, 5, 50)
        self.assertEqual(result["safety_stock"], 0)

    def test_negative_demand(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(-100, 20, 5, 95)

    def test_zero_demand(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(0, 20, 5, 95)

    def test_negative_variability(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, -20, 5, 95)

    def test_zero_lead_time(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, 20, 0, 95)

    def test_negative_lead_time(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, 20, -5, 95)

    def test_service_level_too_low(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, 20, 5, 49)

    def test_service_level_too_high(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, 20, 5, 100)

    def test_infinite_input(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(math.inf, 20, 5, 95)

    def test_nan_input(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(100, math.nan, 5, 95)

    def test_extremely_large_input(self):
        with self.assertRaises(ValueError):
            calculate_safety_stock(1e308, 20, 10, 95)


if __name__ == "__main__":
    unittest.main()
