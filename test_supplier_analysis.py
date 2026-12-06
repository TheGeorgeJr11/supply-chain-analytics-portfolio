"""Automated tests for supplier performance analysis."""

import math
import tempfile
import unittest
from pathlib import Path

from supplier_analysis import (
    calculate_supplier_analysis,
    normalise_weights,
    load_supplier_data,
    DEFAULT_WEIGHTS,
    REQUIRED_COLUMNS,
)


class TestSupplierAnalysis(unittest.TestCase):

    def setUp(self):
        self.records = [
            self.supplier(
                "S001", "Alpha Supplies",
                10, 100, 97, 95, 10000, 100, 5
            ),
            self.supplier(
                "S002", "Beta Trading",
                9, 100, 91, 81, 10000, 800, 7
            ),
            self.supplier(
                "S003", "Gamma Industries",
                11, 100, 99, 98, 10000, 200, 4
            ),
            self.supplier(
                "S004", "Delta Distribution",
                12, 100, 96, 91, 10000, 300, 6
            ),
        ]

    @staticmethod
    def supplier(
        supplier_id, name, cost, placed,
        delivered, on_time, received,
        defective, lead_time
    ):
        return {
            "supplier_id": supplier_id,
            "supplier_name": name,
            "unit_cost": cost,
            "orders_placed": placed,
            "orders_delivered": delivered,
            "on_time_deliveries": on_time,
            "units_received": received,
            "defective_units": defective,
            "average_lead_time_days": lead_time,
        }

    def test_supplier_count(self):
        result = calculate_supplier_analysis(self.records)

        self.assertEqual(
            result["suppliers_analysed"], 4
        )

    def test_default_weights(self):
        weights = normalise_weights(DEFAULT_WEIGHTS)

        self.assertAlmostEqual(weights["cost"], 0.30)
        self.assertAlmostEqual(weights["delivery"], 0.25)
        self.assertAlmostEqual(weights["quality"], 0.25)
        self.assertAlmostEqual(weights["lead_time"], 0.10)
        self.assertAlmostEqual(weights["fulfilment"], 0.10)

    def test_weight_total(self):
        weights = normalise_weights(DEFAULT_WEIGHTS)

        self.assertAlmostEqual(
            sum(weights.values()), 1
        )

    def test_custom_weight_normalisation(self):
        weights = normalise_weights({
            "cost": 2,
            "delivery": 2,
            "quality": 2,
            "lead_time": 2,
            "fulfilment": 2,
        })

        for weight in weights.values():
            self.assertAlmostEqual(weight, 0.2)

    def test_delivery_rate(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]["delivery_rate"],
            (95 / 97) * 100
        )

    def test_quality_rate(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]["quality_rate"],
            99
        )

    def test_fulfilment_rate(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]["fulfilment_rate"],
            97
        )

    def test_cost_score(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]
            ["criterion_scores"]["cost"],
            90
        )

    def test_lead_time_score(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]
            ["criterion_scores"]["lead_time"],
            80
        )

    def test_weighted_score(self):
        result = calculate_supplier_analysis(self.records)

        self.assertAlmostEqual(
            result["recommended_supplier"]["weighted_score"],
            93.93453608247422
        )

    def test_supplier_ranking(self):
        result = calculate_supplier_analysis(self.records)

        self.assertEqual(
            [
                supplier["supplier_id"]
                for supplier in result["suppliers"]
            ],
            ["S001", "S003", "S002", "S004"]
        )

    def test_rank_numbers(self):
        result = calculate_supplier_analysis(self.records)

        self.assertEqual(
            [
                supplier["rank"]
                for supplier in result["suppliers"]
            ],
            [1, 2, 3, 4]
        )

    def test_recommended_supplier(self):
        result = calculate_supplier_analysis(self.records)

        self.assertEqual(
            result["recommended_supplier"]["supplier_id"],
            "S001"
        )

    def test_cost_only_ranking(self):
        result = calculate_supplier_analysis(
            self.records,
            {
                "cost": 100,
                "delivery": 0,
                "quality": 0,
                "lead_time": 0,
                "fulfilment": 0,
            }
        )

        self.assertEqual(
            result["recommended_supplier"]["supplier_id"],
            "S002"
        )

    def test_lead_time_only_ranking(self):
        result = calculate_supplier_analysis(
            self.records,
            {
                "cost": 0,
                "delivery": 0,
                "quality": 0,
                "lead_time": 100,
                "fulfilment": 0,
            }
        )

        self.assertEqual(
            result["recommended_supplier"]["supplier_id"],
            "S003"
        )

    def test_single_supplier(self):
        result = calculate_supplier_analysis(
            [self.records[0]]
        )

        supplier = result["recommended_supplier"]

        self.assertEqual(supplier["rank"], 1)

        self.assertAlmostEqual(
            supplier["criterion_scores"]["cost"], 100
        )

        self.assertAlmostEqual(
            supplier["criterion_scores"]["lead_time"], 100
        )

    def test_equal_scores_tie_breaking(self):
        first = self.records[0].copy()
        second = self.records[0].copy()

        second["supplier_id"] = "S002"

        result = calculate_supplier_analysis(
            [second, first]
        )

        self.assertEqual(
            result["recommended_supplier"]["supplier_id"],
            "S001"
        )

    def test_score_range(self):
        result = calculate_supplier_analysis(self.records)

        for supplier in result["suppliers"]:
            self.assertGreaterEqual(
                supplier["weighted_score"], 0
            )
            self.assertLessEqual(
                supplier["weighted_score"], 100
            )

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            calculate_supplier_analysis([])

    def test_duplicate_supplier_id(self):
        records = self.records + [
            self.records[0].copy()
        ]

        with self.assertRaises(ValueError):
            calculate_supplier_analysis(records)

    def test_empty_supplier_id(self):
        record = self.records[0].copy()
        record["supplier_id"] = ""

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_empty_supplier_name(self):
        record = self.records[0].copy()
        record["supplier_name"] = ""

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_negative_input(self):
        record = self.records[0].copy()
        record["unit_cost"] = -10

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_zero_unit_cost(self):
        record = self.records[0].copy()
        record["unit_cost"] = 0

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_zero_lead_time(self):
        record = self.records[0].copy()
        record["average_lead_time_days"] = 0

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_zero_orders_placed(self):
        record = self.records[0].copy()
        record["orders_placed"] = 0

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_zero_orders_delivered(self):
        record = self.records[0].copy()
        record["orders_delivered"] = 0

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_zero_units_received(self):
        record = self.records[0].copy()
        record["units_received"] = 0

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_excess_delivered_orders(self):
        record = self.records[0].copy()
        record["orders_delivered"] = 101

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_excess_on_time_deliveries(self):
        record = self.records[0].copy()
        record["on_time_deliveries"] = 98

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_excess_defective_units(self):
        record = self.records[0].copy()
        record["defective_units"] = 10001

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_fractional_count(self):
        record = self.records[0].copy()
        record["orders_placed"] = 100.5

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_non_finite_input(self):
        for value in (math.inf, math.nan):
            with self.subTest(value=value):
                record = self.records[0].copy()
                record["unit_cost"] = value

                with self.assertRaises(ValueError):
                    calculate_supplier_analysis([record])

    def test_non_numeric_input(self):
        record = self.records[0].copy()
        record["unit_cost"] = "invalid"

        with self.assertRaises(ValueError):
            calculate_supplier_analysis([record])

    def test_negative_weight(self):
        weights = DEFAULT_WEIGHTS.copy()
        weights["cost"] = -10

        with self.assertRaises(ValueError):
            normalise_weights(weights)

    def test_zero_total_weight(self):
        weights = {
            criterion: 0
            for criterion in DEFAULT_WEIGHTS
        }

        with self.assertRaises(ValueError):
            normalise_weights(weights)

    def test_missing_weight_criterion(self):
        weights = DEFAULT_WEIGHTS.copy()
        del weights["cost"]

        with self.assertRaises(ValueError):
            normalise_weights(weights)

    def test_extra_weight_criterion(self):
        weights = DEFAULT_WEIGHTS.copy()
        weights["sustainability"] = 10

        with self.assertRaises(ValueError):
            normalise_weights(weights)

    def test_non_finite_weight(self):
        for value in (math.inf, math.nan):
            with self.subTest(value=value):
                weights = DEFAULT_WEIGHTS.copy()
                weights["cost"] = value

                with self.assertRaises(ValueError):
                    normalise_weights(weights)

    def test_valid_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "suppliers.csv"

            header = ",".join(REQUIRED_COLUMNS)

            values = ",".join(
                str(self.records[0][column])
                for column in REQUIRED_COLUMNS
            )

            path.write_text(
                header + "\n" + values + "\n",
                encoding="utf-8"
            )

            records = load_supplier_data(path)
            result = calculate_supplier_analysis(records)

            self.assertEqual(
                result["suppliers_analysed"], 1
            )

            self.assertEqual(
                result["recommended_supplier"]["supplier_id"],
                "S001"
            )

    def test_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"

            path.write_text(
                "supplier_id,supplier_name\n"
                "S001,Alpha Supplies\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                load_supplier_data(path)

    def test_missing_csv_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_supplier_data(path)


if __name__ == "__main__":
    unittest.main()
