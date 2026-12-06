"""Automated tests for the Reorder Point Calculator."""

import math
import unittest

from reorder_point_calculator import calculate_reorder_point


class TestReorderPointCalculator(unittest.TestCase):

    def test_expected_demand(self):
        result = calculate_reorder_point(100, 5, 74, 450, 100, 20)
        self.assertAlmostEqual(result["expected_demand"], 500)

    def test_standard_reorder_point(self):
        result = calculate_reorder_point(100, 5, 74, 450, 100, 20)
        self.assertAlmostEqual(result["reorder_point"], 574)

    def test_inventory_position(self):
        result = calculate_reorder_point(100, 5, 74, 450, 100, 20)
        self.assertAlmostEqual(result["inventory_position"], 530)

    def test_inventory_gap(self):
        result = calculate_reorder_point(100, 5, 74, 450, 100, 20)
        self.assertAlmostEqual(result["inventory_gap"], -44)

    def test_reorder_required(self):
        result = calculate_reorder_point(100, 5, 74, 450, 100, 20)
        self.assertTrue(result["reorder_required"])

    def test_no_reorder_required(self):
        result = calculate_reorder_point(100, 5, 74, 700, 100, 20)
        self.assertFalse(result["reorder_required"])

    def test_exact_reorder_point(self):
        result = calculate_reorder_point(100, 5, 74, 494, 100, 20)
        self.assertTrue(result["reorder_required"])
        self.assertAlmostEqual(result["inventory_gap"], 0)

    def test_rounding_up(self):
        result = calculate_reorder_point(10.5, 3, 5, 30, 0, 0)
        self.assertEqual(result["recommended_reorder_point"], 37)

    def test_zero_safety_stock(self):
        result = calculate_reorder_point(100, 5, 0, 450, 0, 0)
        self.assertAlmostEqual(result["reorder_point"], 500)

    def test_zero_inventory(self):
        result = calculate_reorder_point(100, 5, 74, 0, 0, 0)
        self.assertTrue(result["reorder_required"])

    def test_negative_inventory_position(self):
        result = calculate_reorder_point(100, 5, 74, 10, 0, 50)
        self.assertAlmostEqual(result["inventory_position"], -40)
        self.assertTrue(result["reorder_required"])

    def test_zero_demand(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(0, 5, 74, 450, 100, 20)

    def test_zero_lead_time(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(100, 0, 74, 450, 100, 20)

    def test_negative_demand(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(-100, 5, 74, 450, 100, 20)

    def test_negative_lead_time(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(100, -5, 74, 450, 100, 20)

    def test_negative_safety_stock(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(100, 5, -74, 450, 100, 20)

    def test_negative_inventory_inputs(self):
        for index in (3, 4, 5):
            with self.subTest(index=index):
                inputs = [100, 5, 74, 450, 100, 20]
                inputs[index] = -1

                with self.assertRaises(ValueError):
                    calculate_reorder_point(*inputs)

    def test_infinite_input(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(math.inf, 5, 74, 450, 100, 20)

    def test_nan_input(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(100, math.nan, 74, 450, 100, 20)

    def test_extremely_large_input(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(1e308, 10, 74, 450, 100, 20)


if __name__ == "__main__":
    unittest.main()