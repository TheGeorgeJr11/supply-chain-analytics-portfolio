"""Unified command-line interface for the Supply Chain Analytics Toolkit."""

import eoq_calculator
import safety_stock_calculator
import reorder_point_calculator
import abc_analysis
import warehouse_kpi_analysis
import demand_forecasting
import supplier_analysis


def display_menu():
    """Display the available analytical tools."""

    print("\n" + "=" * 55)
    print("       SUPPLY CHAIN ANALYTICS TOOLKIT")
    print("=" * 55)
    print("Inventory | Operations | Procurement | Forecasting")
    print("-" * 55)

    print("1. Economic Order Quantity (EOQ)")
    print("2. Safety Stock Calculator")
    print("3. Reorder Point Calculator")
    print("4. ABC Inventory Analysis")
    print("5. Warehouse KPI Analysis")
    print("6. Demand Forecasting")
    print("7. Supplier Performance Analysis")

    print("-" * 55)
    print("0. Exit Toolkit")
    print("=" * 55)


def main():
    """Run the unified interactive toolkit."""

    tools = {
        "1": eoq_calculator.main,
        "2": safety_stock_calculator.main,
        "3": reorder_point_calculator.main,
        "4": abc_analysis.main,
        "5": warehouse_kpi_analysis.main,
        "6": demand_forecasting.main,
        "7": supplier_analysis.main,
    }

    try:
        while True:

            display_menu()

            choice = input(
                "Select an option (0-7): "
            ).strip()

            if choice == "0":
                print("\nThank you for using the toolkit.")
                break

            if choice not in tools:
                print(
                    "\nInvalid selection. "
                    "Please enter a number from 0 to 7."
                )
                continue

            print("\n" + "-" * 55)

            tools[choice]()

            print("-" * 55)

            input(
                "\nPress Enter to return to the main menu..."
            )

    except (KeyboardInterrupt, EOFError):
        print("\n\nToolkit closed safely.")


if __name__ == "__main__":
    main()
