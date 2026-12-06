"""Warehouse operational performance and KPI analysis."""

import csv
import math
from datetime import date
from pathlib import Path

from csv_utils import load_validated_csv


REQUIRED_COLUMNS = (
    "date",
    "orders_received",
    "orders_dispatched",
    "orders_dispatched_on_time",
    "orders_fulfilled",
    "units_picked",
    "picking_errors",
    "picking_labour_hours",
    "total_labour_cost",
)

NUMERIC_COLUMNS = REQUIRED_COLUMNS[1:]
COUNT_COLUMNS = REQUIRED_COLUMNS[1:7]


def calculate_warehouse_kpis(records):
    """Calculate warehouse KPIs from daily operational records."""

    if not records:
        raise ValueError("At least one daily record is required.")

    totals = {
        column: 0.0 for column in NUMERIC_COLUMNS
    }

    seen_dates = set()

    for record in records:

        record_date = date.fromisoformat(
            str(record["date"]).strip()
        )

        if record_date in seen_dates:
            raise ValueError(
                f"Duplicate date: {record_date}"
            )

        seen_dates.add(record_date)

        values = {}

        for column in NUMERIC_COLUMNS:

            value = float(record[column])

            if not math.isfinite(value) or value < 0:
                raise ValueError(
                    f"{column} must be finite and non-negative."
                )

            if column in COUNT_COLUMNS and not value.is_integer():
                raise ValueError(
                    f"{column} must be a whole number."
                )

            values[column] = value

        if (
            values["orders_dispatched_on_time"]
            > values["orders_dispatched"]
        ):
            raise ValueError(
                "On-time dispatches cannot exceed total dispatches."
            )

        if (
            values["orders_fulfilled"]
            > values["orders_received"]
        ):
            raise ValueError(
                "Fulfilled orders cannot exceed received orders."
            )

        if values["picking_errors"] > values["units_picked"]:
            raise ValueError(
                "Picking errors cannot exceed units picked."
            )

        if (
            values["units_picked"] > 0
            and values["picking_labour_hours"] == 0
        ):
            raise ValueError(
                "Picking activity requires positive labour hours."
            )

        for column in NUMERIC_COLUMNS:
            totals[column] += values[column]

            if not math.isfinite(totals[column]):
                raise ValueError(
                    f"{column} exceeds supported numerical range."
                )

    def safe_ratio(numerator, denominator, multiplier=1):
        """Return None when a KPI cannot be calculated."""

        if denominator == 0:
            return None

        result = (numerator / denominator) * multiplier

        if not math.isfinite(result):
            raise ValueError(
                "Calculated KPI exceeds supported numerical range."
            )

        return result

    return {
        "days_analysed": len(records),

        "total_orders_received":
            totals["orders_received"],

        "total_orders_dispatched":
            totals["orders_dispatched"],

        "total_orders_fulfilled":
            totals["orders_fulfilled"],

        "total_units_picked":
            totals["units_picked"],

        "total_picking_errors":
            totals["picking_errors"],

        "total_picking_labour_hours":
            totals["picking_labour_hours"],

        "total_labour_cost":
            totals["total_labour_cost"],

        "on_time_dispatch_rate": safe_ratio(
            totals["orders_dispatched_on_time"],
            totals["orders_dispatched"],
            100
        ),

        "picking_accuracy": safe_ratio(
            totals["units_picked"] - totals["picking_errors"],
            totals["units_picked"],
            100
        ),

        "picking_productivity": safe_ratio(
            totals["units_picked"],
            totals["picking_labour_hours"]
        ),

        "order_fulfilment_rate": safe_ratio(
            totals["orders_fulfilled"],
            totals["orders_received"],
            100
        ),

        "labour_cost_per_order": safe_ratio(
            totals["total_labour_cost"],
            totals["orders_dispatched"]
        ),
    }


def load_warehouse_data(filename):
    """Load and validate warehouse operational CSV records."""

    return load_validated_csv(
        filename,
        REQUIRED_COLUMNS
    )


def format_kpi(value, suffix=""):
    """Format a KPI or indicate that it is unavailable."""

    if value is None:
        return "N/A"

    return f"{value:,.2f}{suffix}"


def main():
    """Run warehouse KPI analysis."""

    print("Warehouse KPI Analysis")
    print("----------------------")

    try:
        filename = input(
            "Enter CSV filename: "
        ).strip().strip('"')

        if not filename:
            raise ValueError("A CSV filename is required.")

        records = load_warehouse_data(Path(filename))
        results = calculate_warehouse_kpis(records)

        print("\n--- Operational Summary ---")

        print(
            f"Days analysed: "
            f"{results['days_analysed']}"
        )

        print(
            f"Total orders received: "
            f"{results['total_orders_received']:,.0f}"
        )

        print(
            f"Total orders dispatched: "
            f"{results['total_orders_dispatched']:,.0f}"
        )

        print(
            f"Total orders fulfilled: "
            f"{results['total_orders_fulfilled']:,.0f}"
        )

        print(
            f"Total units picked: "
            f"{results['total_units_picked']:,.0f}"
        )

        print(
            f"Total picking errors: "
            f"{results['total_picking_errors']:,.0f}"
        )

        print(
            f"Total picking labour hours: "
            f"{results['total_picking_labour_hours']:,.2f}"
        )

        print(
            f"Total labour cost: "
            f"{results['total_labour_cost']:,.2f}"
        )

        print("\n--- Warehouse KPI Results ---")

        print(
            "On-time dispatch rate: "
            + format_kpi(
                results["on_time_dispatch_rate"], "%"
            )
        )

        print(
            "Picking accuracy: "
            + format_kpi(
                results["picking_accuracy"], "%"
            )
        )

        print(
            "Picking productivity: "
            + format_kpi(
                results["picking_productivity"],
                " units/hour"
            )
        )

        print(
            "Order fulfilment rate: "
            + format_kpi(
                results["order_fulfilment_rate"], "%"
            )
        )

        print(
            "Labour cost per dispatched order: "
            + format_kpi(
                results["labour_cost_per_order"]
            )
        )

    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
        csv.Error
    ) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
