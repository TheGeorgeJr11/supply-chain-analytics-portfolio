"""Automated tests for warehouse KPI analysis."""

import math
import tempfile
import unittest
from pathlib import Path

from warehouse_kpi_analysis import (
    calculate_warehouse_kpis,
    load_warehouse_data,
    format_kpi,
    REQUIRED_COLUMNS,
)


class TestWarehouseKPIAnalysis(unittest.TestCase):

    def setUp(self):
        self.record = {
            "date": "2026-11-23",
            "orders_received": 1250,
            "orders_dispatched": 1200,
            "orders_dispatched_on_time": 1176,
            "orders_fulfilled": 1200,
            "units_picked": 6000,
            "picking_errors": 30,
            "picking_labour_hours": 40,
            "total_labour_cost": 1500,
        }

    def test_days_analysed(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["days_analysed"], 1)

    def test_total_orders_received(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_orders_received"], 1250)

    def test_total_orders_dispatched(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_orders_dispatched"], 1200)

    def test_total_orders_fulfilled(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_orders_fulfilled"], 1200)

    def test_total_units_picked(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_units_picked"], 6000)

    def test_total_picking_errors(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_picking_errors"], 30)

    def test_total_labour_hours(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(
            result["total_picking_labour_hours"], 40
        )

    def test_total_labour_cost(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertEqual(result["total_labour_cost"], 1500)

    def test_on_time_dispatch_rate(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertAlmostEqual(
            result["on_time_dispatch_rate"], 98
        )

    def test_picking_accuracy(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertAlmostEqual(
            result["picking_accuracy"], 99.5
        )

    def test_picking_productivity(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertAlmostEqual(
            result["picking_productivity"], 150
        )

    def test_order_fulfilment_rate(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertAlmostEqual(
            result["order_fulfilment_rate"], 96
        )

    def test_labour_cost_per_order(self):
        result = calculate_warehouse_kpis([self.record])
        self.assertAlmostEqual(
            result["labour_cost_per_order"], 1.25
        )

    def test_multiple_days(self):
        second = self.record.copy()
        second["date"] = "2026-11-24"

        result = calculate_warehouse_kpis(
            [self.record, second]
        )

        self.assertEqual(result["days_analysed"], 2)
        self.assertEqual(
            result["total_orders_dispatched"], 2400
        )

    def test_weighted_dispatch_rate(self):
        second = self.record.copy()
        second["date"] = "2026-11-24"
        second["orders_dispatched"] = 100
        second["orders_dispatched_on_time"] = 50

        result = calculate_warehouse_kpis(
            [self.record, second]
        )

        expected = (1226 / 1300) * 100

        self.assertAlmostEqual(
            result["on_time_dispatch_rate"], expected
        )

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([])

    def test_duplicate_date(self):
        with self.assertRaises(ValueError):
            calculate_warehouse_kpis(
                [self.record, self.record.copy()]
            )

    def test_invalid_date(self):
        record = self.record.copy()
        record["date"] = "invalid"

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_negative_input(self):
        record = self.record.copy()
        record["units_picked"] = -100

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_fractional_order_count(self):
        record = self.record.copy()
        record["orders_received"] = 1250.5

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_infinite_input(self):
        record = self.record.copy()
        record["total_labour_cost"] = math.inf

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_nan_input(self):
        record = self.record.copy()
        record["units_picked"] = math.nan

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_excess_on_time_dispatches(self):
        record = self.record.copy()
        record["orders_dispatched_on_time"] = 1300

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_excess_fulfilled_orders(self):
        record = self.record.copy()
        record["orders_fulfilled"] = 1300

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_excess_picking_errors(self):
        record = self.record.copy()
        record["picking_errors"] = 7000

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_zero_hours_with_picking_activity(self):
        record = self.record.copy()
        record["picking_labour_hours"] = 0

        with self.assertRaises(ValueError):
            calculate_warehouse_kpis([record])

    def test_zero_activity(self):
        record = {
            column: 0 for column in REQUIRED_COLUMNS
        }

        record["date"] = "2026-11-23"

        result = calculate_warehouse_kpis([record])

        for key in (
            "on_time_dispatch_rate",
            "picking_accuracy",
            "picking_productivity",
            "order_fulfilment_rate",
            "labour_cost_per_order",
        ):
            self.assertIsNone(result[key])

    def test_format_unavailable_kpi(self):
        self.assertEqual(format_kpi(None), "N/A")

    def test_format_percentage(self):
        self.assertEqual(
            format_kpi(98, "%"), "98.00%"
        )

    def test_valid_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "warehouse.csv"

            header = ",".join(REQUIRED_COLUMNS)
            values = ",".join(
                str(self.record[column])
                for column in REQUIRED_COLUMNS
            )

            path.write_text(
                header + "\n" + values + "\n",
                encoding="utf-8"
            )

            records = load_warehouse_data(path)
            result = calculate_warehouse_kpis(records)

            self.assertEqual(
                result["total_orders_dispatched"], 1200
            )

    def test_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"

            path.write_text(
                "date,orders_received\n2026-11-23,100\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                load_warehouse_data(path)

    def test_missing_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_warehouse_data(path)


if __name__ == "__main__":
    unittest.main()