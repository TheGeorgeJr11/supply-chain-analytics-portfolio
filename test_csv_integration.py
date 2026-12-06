"""Integration tests for shared CSV validation."""

import csv
import tempfile
import unittest
from pathlib import Path

from abc_analysis import load_products
from warehouse_kpi_analysis import load_warehouse_data
from demand_forecasting import load_demand_data
from supplier_analysis import load_supplier_data


class CSVIntegrationTests:
    """Reusable integration tests for CSV-based modules."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "data.csv"

    def write_csv(self, headers, values):
        with self.path.open(
            mode="w",
            encoding="utf-8",
            newline=""
        ) as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            writer.writerow(values)

    def test_valid_csv(self):
        self.write_csv(self.headers, self.values)

        records = self.loader(self.path)

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0],
            dict(zip(self.headers, self.values))
        )

    def test_duplicate_headers(self):
        headers = self.headers + [self.headers[0]]
        values = self.values + [self.values[0]]

        self.write_csv(headers, values)

        with self.assertRaisesRegex(
            ValueError, "duplicate column headers"
        ):
            self.loader(self.path)

    def test_missing_field(self):
        self.write_csv(
            self.headers,
            self.values[:-1]
        )

        with self.assertRaisesRegex(
            ValueError, "missing field"
        ):
            self.loader(self.path)

    def test_extra_field(self):
        self.write_csv(
            self.headers,
            self.values + ["unexpected"]
        )

        with self.assertRaisesRegex(
            ValueError, "extra fields"
        ):
            self.loader(self.path)

    def test_empty_required_value(self):
        values = self.values.copy()
        values[0] = ""

        self.write_csv(self.headers, values)

        with self.assertRaisesRegex(
            ValueError, "empty required value"
        ):
            self.loader(self.path)


class TestABCCSVIntegration(
    CSVIntegrationTests, unittest.TestCase
):
    loader = staticmethod(load_products)

    headers = [
        "product_id",
        "product_name",
        "annual_demand",
        "unit_cost",
    ]

    values = [
        "P001",
        "Sample Product",
        "100",
        "10",
    ]


class TestWarehouseCSVIntegration(
    CSVIntegrationTests, unittest.TestCase
):
    loader = staticmethod(load_warehouse_data)

    headers = [
        "date",
        "orders_received",
        "orders_dispatched",
        "orders_dispatched_on_time",
        "orders_fulfilled",
        "units_picked",
        "picking_errors",
        "picking_labour_hours",
        "total_labour_cost",
    ]

    values = [
        "2026-01-01",
        "100",
        "95",
        "90",
        "95",
        "500",
        "5",
        "8",
        "120",
    ]


class TestDemandCSVIntegration(
    CSVIntegrationTests, unittest.TestCase
):
    loader = staticmethod(load_demand_data)

    headers = [
        "date",
        "demand",
    ]

    values = [
        "2026-01-01",
        "100",
    ]


class TestSupplierCSVIntegration(
    CSVIntegrationTests, unittest.TestCase
):
    loader = staticmethod(load_supplier_data)

    headers = [
        "supplier_id",
        "supplier_name",
        "unit_cost",
        "orders_placed",
        "orders_delivered",
        "on_time_deliveries",
        "units_received",
        "defective_units",
        "average_lead_time_days",
    ]

    values = [
        "S001",
        "Sample Supplier",
        "10",
        "100",
        "95",
        "90",
        "1000",
        "10",
        "5",
    ]


if __name__ == "__main__":
    unittest.main()
