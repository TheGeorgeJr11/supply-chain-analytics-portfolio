"""Numerical accuracy tests across supply chain modules."""

import math
import unittest

from eoq_calculator import calculate_eoq
from safety_stock_calculator import calculate_safety_stock
from reorder_point_calculator import calculate_reorder_point
from abc_analysis import calculate_abc_analysis
from warehouse_kpi_analysis import calculate_warehouse_kpis
from demand_forecasting import (
    calculate_demand_forecasts,
    calculate_forecast_accuracy,
)
from supplier_analysis import calculate_supplier_analysis


class TestNumericalAccuracy(unittest.TestCase):

    def test_eoq_known_result(self):
        result = calculate_eoq(10000, 50, 2)

        self.assertAlmostEqual(
            result["eoq"], math.sqrt(500000)
        )

    def test_eoq_cost_equilibrium(self):
        result = calculate_eoq(10000, 50, 2)

        self.assertAlmostEqual(
            result["annual_ordering_cost"],
            result["annual_holding_cost"]
        )

        self.assertAlmostEqual(
            result["total_cost"], math.sqrt(2000000)
        )

    def test_safety_stock_known_result(self):
        result = calculate_safety_stock(
            100, 20, 5, 95
        )

        self.assertAlmostEqual(
            result["safety_stock"], 73.5601, places=3
        )

        self.assertEqual(
            result["recommended_safety_stock"], 74
        )

        self.assertEqual(
            result["recommended_reorder_point"], 574
        )

    def test_zero_variability_safety_stock(self):
        result = calculate_safety_stock(
            100, 0, 5, 95
        )

        self.assertEqual(result["safety_stock"], 0)

        self.assertEqual(
            result["recommended_reorder_point"], 500
        )

    def test_inventory_position(self):
        result = calculate_reorder_point(
            100, 5, 100, 400, 250, 50
        )

        self.assertEqual(
            result["inventory_position"], 600
        )

        self.assertEqual(
            result["recommended_reorder_point"], 600
        )

        self.assertTrue(result["reorder_required"])

    def test_cross_module_rounding(self):
        safety = calculate_safety_stock(
            20.08, 5, 5, 95
        )

        reorder = calculate_reorder_point(
            20.08,
            5,
            safety["safety_stock"],
            100,
            20,
            0
        )

        self.assertAlmostEqual(
            safety["reorder_point"],
            reorder["reorder_point"]
        )

        self.assertEqual(
            safety["recommended_reorder_point"],
            reorder["recommended_reorder_point"]
        )

    def test_abc_classification_boundaries(self):
        products = [
            {
                "product_id": f"P{index:03d}",
                "product_name": f"Product {index}",
                "annual_demand": value,
                "unit_cost": 1,
            }
            for index, value in enumerate(
                [50, 30, 10, 5, 5], start=1
            )
        ]

        result = calculate_abc_analysis(products)

        self.assertEqual(
            [item["category"] for item in result],
            ["A", "A", "B", "B", "C"]
        )

    def test_abc_percentage_total(self):
        products = [
            {
                "product_id": str(index),
                "product_name": f"Product {index}",
                "annual_demand": value,
                "unit_cost": 1,
            }
            for index, value in enumerate(
                [17, 13, 11, 7, 3], start=1
            )
        ]

        result = calculate_abc_analysis(products)

        self.assertAlmostEqual(
            math.fsum(
                item["percentage"] for item in result
            ),
            100
        )

    def test_warehouse_kpi_calculations(self):
        records = [{
            "date": "2026-01-01",
            "orders_received": 100,
            "orders_dispatched": 80,
            "orders_dispatched_on_time": 72,
            "orders_fulfilled": 75,
            "units_picked": 500,
            "picking_errors": 5,
            "picking_labour_hours": 10,
            "total_labour_cost": 200,
        }]

        result = calculate_warehouse_kpis(records)

        expected = {
            "on_time_dispatch_rate": 90,
            "picking_accuracy": 99,
            "picking_productivity": 50,
            "order_fulfilment_rate": 75,
            "labour_cost_per_order": 2.5,
        }

        for metric, value in expected.items():
            with self.subTest(metric=metric):
                self.assertAlmostEqual(
                    result[metric], value
                )

    def test_warehouse_weighted_aggregation(self):
        records = [
            {
                "date": "2026-01-01",
                "orders_received": 100,
                "orders_dispatched": 100,
                "orders_dispatched_on_time": 100,
                "orders_fulfilled": 100,
                "units_picked": 100,
                "picking_errors": 0,
                "picking_labour_hours": 2,
                "total_labour_cost": 40,
            },
            {
                "date": "2026-01-02",
                "orders_received": 300,
                "orders_dispatched": 300,
                "orders_dispatched_on_time": 240,
                "orders_fulfilled": 300,
                "units_picked": 300,
                "picking_errors": 0,
                "picking_labour_hours": 6,
                "total_labour_cost": 120,
            },
        ]

        result = calculate_warehouse_kpis(records)

        self.assertAlmostEqual(
            result["on_time_dispatch_rate"], 85
        )

    def test_forecasting_known_results(self):
        records = [
            {
                "date": f"2026-01-{index:02d}",
                "demand": demand,
            }
            for index, demand in enumerate(
                [100, 120, 140, 160], start=1
            )
        ]

        result = calculate_demand_forecasts(
            records, window=3, alpha=0.5
        )

        expected = {
            "Naive": 160,
            "Moving Average": 140,
            "Exponential Smoothing": 142.5,
        }

        for method, value in expected.items():
            with self.subTest(method=method):
                self.assertAlmostEqual(
                    result["next_forecasts"][method],
                    value
                )

    def test_forecast_accuracy_metrics(self):
        result = calculate_forecast_accuracy(
            [100, 200], [80, 220]
        )

        self.assertAlmostEqual(result["mae"], 20)
        self.assertAlmostEqual(result["rmse"], 20)
        self.assertAlmostEqual(result["mape"], 15)
        self.assertAlmostEqual(result["bias"], 0)

    def test_supplier_perfect_score(self):
        records = [{
            "supplier_id": "S001",
            "supplier_name": "Sample Supplier",
            "unit_cost": 10,
            "orders_placed": 100,
            "orders_delivered": 100,
            "on_time_deliveries": 100,
            "units_received": 1000,
            "defective_units": 0,
            "average_lead_time_days": 5,
        }]

        result = calculate_supplier_analysis(records)

        self.assertAlmostEqual(
            result["suppliers"][0]["weighted_score"],
            100
        )

    def test_supplier_weighted_score(self):
        records = [{
            "supplier_id": "S001",
            "supplier_name": "Sample Supplier",
            "unit_cost": 10,
            "orders_placed": 100,
            "orders_delivered": 80,
            "on_time_deliveries": 72,
            "units_received": 1000,
            "defective_units": 50,
            "average_lead_time_days": 5,
        }]

        result = calculate_supplier_analysis(records)

        self.assertAlmostEqual(
            result["suppliers"][0]["weighted_score"],
            94.25
        )


if __name__ == "__main__":
    unittest.main()
