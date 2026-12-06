"""Automated tests for demand forecasting analysis."""

import math
import tempfile
import unittest
from pathlib import Path

from demand_forecasting import (
    calculate_demand_forecasts,
    calculate_forecast_accuracy,
    load_demand_data,
    format_metric,
)


class TestDemandForecasting(unittest.TestCase):

    def setUp(self):
        demands = [
            1000, 1100, 1050, 1200, 1150,
            1300, 1250, 1400, 1350, 1500, 1600
        ]

        self.records = [
            {
                "date": f"2026-{month:02d}-01",
                "demand": demand,
            }
            for month, demand in enumerate(demands, start=1)
        ]

    def test_periods_analysed(self):
        result = calculate_demand_forecasts(self.records)
        self.assertEqual(result["periods_analysed"], 11)

    def test_evaluation_periods(self):
        result = calculate_demand_forecasts(self.records)
        self.assertEqual(result["evaluation_periods"], 8)

    def test_naive_forecast(self):
        result = calculate_demand_forecasts(self.records)

        self.assertAlmostEqual(
            result["next_forecasts"]["Naive"], 1600
        )

    def test_moving_average_forecast(self):
        result = calculate_demand_forecasts(self.records)

        self.assertAlmostEqual(
            result["next_forecasts"]["Moving Average"],
            1483.3333333333333
        )

    def test_exponential_smoothing_forecast(self):
        result = calculate_demand_forecasts(self.records)

        self.assertAlmostEqual(
            result["next_forecasts"]["Exponential Smoothing"],
            1423.05459136
        )

    def test_alternative_moving_average_window(self):
        result = calculate_demand_forecasts(
            self.records, window=2
        )

        self.assertAlmostEqual(
            result["next_forecasts"]["Moving Average"],
            1550
        )

    def test_alpha_equals_one(self):
        result = calculate_demand_forecasts(
            self.records, alpha=1
        )

        self.assertAlmostEqual(
            result["next_forecasts"]["Exponential Smoothing"],
            1600
        )

    def test_mean_absolute_error(self):
        result = calculate_forecast_accuracy(
            [100, 200], [90, 220]
        )

        self.assertAlmostEqual(result["mae"], 15)

    def test_root_mean_squared_error(self):
        result = calculate_forecast_accuracy(
            [100, 200], [90, 220]
        )

        self.assertAlmostEqual(
            result["rmse"], math.sqrt(250)
        )

    def test_mean_absolute_percentage_error(self):
        result = calculate_forecast_accuracy(
            [100, 200], [90, 220]
        )

        self.assertAlmostEqual(result["mape"], 10)

    def test_positive_forecast_bias(self):
        result = calculate_forecast_accuracy(
            [100, 200], [90, 220]
        )

        self.assertAlmostEqual(result["bias"], 5)

    def test_negative_forecast_bias(self):
        result = calculate_forecast_accuracy(
            [100, 200], [90, 180]
        )

        self.assertAlmostEqual(result["bias"], -15)

    def test_perfect_forecast(self):
        result = calculate_forecast_accuracy(
            [100, 200], [100, 200]
        )

        for metric in ("mae", "rmse", "mape", "bias"):
            self.assertAlmostEqual(result[metric], 0)

    def test_mape_excludes_zero_actuals(self):
        result = calculate_forecast_accuracy(
            [0, 100], [50, 90]
        )

        self.assertAlmostEqual(result["mape"], 10)

    def test_mape_unavailable(self):
        result = calculate_forecast_accuracy(
            [0, 0], [10, 20]
        )

        self.assertIsNone(result["mape"])

    def test_best_forecasting_method(self):
        result = calculate_demand_forecasts(self.records)

        self.assertEqual(
            result["best_method"], "Naive"
        )

        self.assertAlmostEqual(
            result["recommended_forecast"], 1600
        )

    def test_sample_forecast_accuracy(self):
        result = calculate_demand_forecasts(self.records)

        self.assertAlmostEqual(
            result["accuracy"]["Naive"]["mae"], 106.25
        )

        self.assertAlmostEqual(
            result["accuracy"]["Moving Average"]["mae"],
            116.66666666666667
        )

        self.assertAlmostEqual(
            result["accuracy"]["Exponential Smoothing"]["mae"],
            161.2727464
        )

    def test_chronological_sorting(self):
        original = calculate_demand_forecasts(self.records)

        reversed_result = calculate_demand_forecasts(
            list(reversed(self.records))
        )

        self.assertEqual(
            original["next_forecasts"],
            reversed_result["next_forecasts"]
        )

    def test_no_future_data_leakage(self):
        original = calculate_demand_forecasts(self.records)

        modified = [
            record.copy() for record in self.records
        ]

        modified[3]["demand"] = 99999

        updated = calculate_demand_forecasts(modified)

        for method in original["historical_forecasts"]:
            self.assertAlmostEqual(
                original["historical_forecasts"][method][3],
                updated["historical_forecasts"][method][3]
            )

    def test_constant_demand(self):
        records = [
            {
                "date": f"2026-{month:02d}-01",
                "demand": 100,
            }
            for month in range(1, 7)
        ]

        result = calculate_demand_forecasts(records)

        for forecast in result["next_forecasts"].values():
            self.assertAlmostEqual(forecast, 100)

        for metrics in result["accuracy"].values():
            self.assertAlmostEqual(metrics["mae"], 0)

    def test_zero_demand(self):
        records = [
            {
                "date": f"2026-{month:02d}-01",
                "demand": 0,
            }
            for month in range(1, 7)
        ]

        result = calculate_demand_forecasts(records)

        for forecast in result["next_forecasts"].values():
            self.assertAlmostEqual(forecast, 0)

        for metrics in result["accuracy"].values():
            self.assertIsNone(metrics["mape"])

    def test_insufficient_records(self):
        with self.assertRaises(ValueError):
            calculate_demand_forecasts(
                self.records[:3]
            )

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            calculate_demand_forecasts([])

    def test_invalid_window(self):
        for window in (0, -1, 2.5, True):
            with self.subTest(window=window):
                with self.assertRaises(ValueError):
                    calculate_demand_forecasts(
                        self.records, window=window
                    )

    def test_invalid_alpha(self):
        for alpha in (0, -0.5, 1.5, math.inf, math.nan):
            with self.subTest(alpha=alpha):
                with self.assertRaises(ValueError):
                    calculate_demand_forecasts(
                        self.records, alpha=alpha
                    )

    def test_duplicate_date(self):
        records = self.records + [
            self.records[0].copy()
        ]

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_invalid_date(self):
        records = [
            record.copy() for record in self.records
        ]

        records[0]["date"] = "invalid"

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_negative_demand(self):
        records = [
            record.copy() for record in self.records
        ]

        records[0]["demand"] = -100

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_non_finite_demand(self):
        for demand in (math.inf, math.nan):
            with self.subTest(demand=demand):

                records = [
                    record.copy() for record in self.records
                ]

                records[0]["demand"] = demand

                with self.assertRaises(ValueError):
                    calculate_demand_forecasts(records)

    def test_non_numeric_demand(self):
        records = [
            record.copy() for record in self.records
        ]

        records[0]["demand"] = "invalid"

        with self.assertRaises(ValueError):
            calculate_demand_forecasts(records)

    def test_mismatched_accuracy_inputs(self):
        with self.assertRaises(ValueError):
            calculate_forecast_accuracy(
                [100, 200], [100]
            )

    def test_empty_accuracy_inputs(self):
        with self.assertRaises(ValueError):
            calculate_forecast_accuracy([], [])

    def test_invalid_accuracy_values(self):
        with self.assertRaises(ValueError):
            calculate_forecast_accuracy(
                [100, 200], [100, -50]
            )

    def test_valid_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demand.csv"

            path.write_text(
                "date,demand\n"
                "2026-01-01,100\n"
                "2026-02-01,200\n"
                "2026-03-01,300\n"
                "2026-04-01,400\n",
                encoding="utf-8"
            )

            records = load_demand_data(path)
            result = calculate_demand_forecasts(records)

            self.assertEqual(
                result["periods_analysed"], 4
            )

            self.assertAlmostEqual(
                result["next_forecasts"]["Naive"], 400
            )

    def test_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"

            path.write_text(
                "date,sales\n2026-01-01,100\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                load_demand_data(path)

    def test_missing_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_demand_data(path)

    def test_format_unavailable_metric(self):
        self.assertEqual(format_metric(None), "N/A")

    def test_format_percentage_metric(self):
        self.assertEqual(
            format_metric(7.88, "%"), "7.88%"
        )


if __name__ == "__main__":
    unittest.main()
