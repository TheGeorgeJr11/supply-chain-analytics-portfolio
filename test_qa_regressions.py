"""Regression tests for quality-assurance improvements."""

import unittest

from abc_analysis import calculate_abc_analysis
from demand_forecasting import calculate_demand_forecasts


class TestABCIdentifierValidation(unittest.TestCase):
    """Verify that missing product identifiers are rejected."""

    def setUp(self):
        self.product = {
            "product_id": "P001",
            "product_name": "Sample Product",
            "annual_demand": 100,
            "unit_cost": 10,
        }

    def test_none_product_id(self):
        self.product["product_id"] = None

        with self.assertRaises(ValueError):
            calculate_abc_analysis([self.product])

    def test_none_product_name(self):
        self.product["product_name"] = None

        with self.assertRaises(ValueError):
            calculate_abc_analysis([self.product])

    def test_valid_product_identifiers(self):
        results = calculate_abc_analysis([self.product])

        self.assertEqual(results[0]["product_id"], "P001")
        self.assertEqual(
            results[0]["product_name"],
            "Sample Product"
        )

    def test_numeric_zero_product_id(self):
        self.product["product_id"] = 0

        results = calculate_abc_analysis([self.product])

        self.assertEqual(results[0]["product_id"], "0")


class TestForecastPeriodConsistency(unittest.TestCase):
    """Verify consistent historical demand intervals."""

    def make_records(self, dates):
        return [
            {
                "date": period,
                "demand": 100 + index * 10,
            }
            for index, period in enumerate(dates)
        ]

    def test_consecutive_daily_periods(self):
        records = self.make_records([
            "2026-01-01",
            "2026-01-02",
            "2026-01-03",
            "2026-01-04",
        ])

        results = calculate_demand_forecasts(records)

        self.assertEqual(results["periods_analysed"], 4)

    def test_consecutive_weekly_periods(self):
        records = self.make_records([
            "2026-01-01",
            "2026-01-08",
            "2026-01-15",
            "2026-01-22",
        ])

        results = calculate_demand_forecasts(records)

        self.assertEqual(results["periods_analysed"], 4)

    def test_consecutive_monthly_periods(self):
        records = self.make_records([
            "2026-01-01",
            "2026-02-01",
            "2026-03-01",
            "2026-04-01",
        ])

        results = calculate_demand_forecasts(records)

        self.assertEqual(results["periods_analysed"], 4)

    def test_month_end_periods(self):
        records = self.make_records([
            "2026-01-31",
            "2026-02-28",
            "2026-03-31",
            "2026-04-30",
        ])

        results = calculate_demand_forecasts(records)

        self.assertEqual(results["periods_analysed"], 4)

    def test_missing_daily_period(self):
        records = self.make_records([
            "2026-01-01",
            "2026-01-02",
            "2026-01-04",
            "2026-01-05",
        ])

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_missing_weekly_period(self):
        records = self.make_records([
            "2026-01-01",
            "2026-01-08",
            "2026-01-22",
            "2026-01-29",
        ])

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_missing_monthly_period(self):
        records = self.make_records([
            "2026-01-01",
            "2026-02-01",
            "2026-04-01",
            "2026-05-01",
        ])

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_irregular_periods(self):
        records = self.make_records([
            "2026-01-01",
            "2026-01-05",
            "2026-02-11",
            "2026-03-20",
        ])

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)


if __name__ == "__main__":
    unittest.main()
