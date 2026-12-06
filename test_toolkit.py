"""Automated tests for the unified toolkit interface."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import toolkit


class TestToolkitInterface(unittest.TestCase):

    def run_toolkit(self, inputs):
        output = io.StringIO()

        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                toolkit.main()

        return output.getvalue()

    def test_display_menu(self):
        output = io.StringIO()

        with redirect_stdout(output):
            toolkit.display_menu()

        expected_options = [
            "SUPPLY CHAIN ANALYTICS TOOLKIT",
            "1. Economic Order Quantity (EOQ)",
            "2. Safety Stock Calculator",
            "3. Reorder Point Calculator",
            "4. ABC Inventory Analysis",
            "5. Warehouse KPI Analysis",
            "6. Demand Forecasting",
            "7. Supplier Performance Analysis",
            "0. Exit Toolkit",
        ]

        for option in expected_options:
            with self.subTest(option=option):
                self.assertIn(option, output.getvalue())

    def test_normal_exit(self):
        output = self.run_toolkit(["0"])

        self.assertIn(
            "Thank you for using the toolkit.",
            output
        )

    def test_invalid_number(self):
        output = self.run_toolkit(["9", "0"])

        self.assertIn("Invalid selection.", output)

    def test_invalid_text(self):
        output = self.run_toolkit(["hello", "0"])

        self.assertIn("Invalid selection.", output)

    def test_empty_selection(self):
        output = self.run_toolkit(["", "0"])

        self.assertIn("Invalid selection.", output)

    def test_keyboard_interrupt(self):
        output = self.run_toolkit([KeyboardInterrupt()])

        self.assertIn("Toolkit closed safely.", output)

    def test_end_of_input(self):
        output = self.run_toolkit([EOFError()])

        self.assertIn("Toolkit closed safely.", output)

    def test_eoq_selection(self):
        with patch("toolkit.eoq_calculator.main") as module:
            output = self.run_toolkit(["1", "", "0"])

            module.assert_called_once()

            self.assertEqual(
                output.count("SUPPLY CHAIN ANALYTICS TOOLKIT"),
                2
            )

    def test_safety_stock_selection(self):
        with patch(
            "toolkit.safety_stock_calculator.main"
        ) as module:
            self.run_toolkit(["2", "", "0"])

            module.assert_called_once()

    def test_reorder_point_selection(self):
        with patch(
            "toolkit.reorder_point_calculator.main"
        ) as module:
            self.run_toolkit(["3", "", "0"])

            module.assert_called_once()

    def test_abc_selection(self):
        with patch("toolkit.abc_analysis.main") as module:
            self.run_toolkit(["4", "", "0"])

            module.assert_called_once()

    def test_warehouse_selection(self):
        with patch(
            "toolkit.warehouse_kpi_analysis.main"
        ) as module:
            self.run_toolkit(["5", "", "0"])

            module.assert_called_once()

    def test_demand_forecasting_selection(self):
        with patch(
            "toolkit.demand_forecasting.main"
        ) as module:
            self.run_toolkit(["6", "", "0"])

            module.assert_called_once()

    def test_supplier_selection(self):
        with patch(
            "toolkit.supplier_analysis.main"
        ) as module:
            self.run_toolkit(["7", "", "0"])

            module.assert_called_once()


if __name__ == "__main__":
    unittest.main()
