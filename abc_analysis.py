"""ABC inventory analysis based on annual consumption value."""

import csv
import math
from pathlib import Path

from csv_utils import load_validated_csv


def calculate_abc_analysis(products):
    """Classify inventory using annual consumption value."""

    if not products:
        raise ValueError("At least one product is required.")

    results = []
    seen_ids = set()

    for product in products:
        raw_id = product["product_id"]
        raw_name = product["product_name"]

        if raw_id is None or raw_name is None:
            raise ValueError(
                "Product ID and product name are required."
            )

        product_id = str(raw_id).strip()
        product_name = str(raw_name).strip()

        if not product_id or not product_name:
            raise ValueError(
                "Product ID and product name are required."
            )

        if product_id in seen_ids:
            raise ValueError(
                f"Duplicate product ID: {product_id}"
            )

        seen_ids.add(product_id)

        annual_demand = float(product["annual_demand"])
        unit_cost = float(product["unit_cost"])

        if not all(
            math.isfinite(value)
            for value in (annual_demand, unit_cost)
        ):
            raise ValueError("Inputs must be finite numbers.")

        if annual_demand < 0 or unit_cost < 0:
            raise ValueError(
                "Demand and unit cost cannot be negative."
            )

        annual_value = annual_demand * unit_cost

        if not math.isfinite(annual_value):
            raise ValueError(
                "Annual consumption value exceeds supported range."
            )

        if annual_demand > 0 and unit_cost > 0 and annual_value == 0:
            raise ValueError(
                "Annual consumption value is below supported range."
            )

        results.append({
            "product_id": product_id,
            "product_name": product_name,
            "annual_demand": annual_demand,
            "unit_cost": unit_cost,
            "annual_value": annual_value,
        })

    results.sort(
        key=lambda item: (
            -item["annual_value"],
            item["product_id"]
        )
    )

    total_value = math.fsum(
        item["annual_value"] for item in results
    )

    if total_value <= 0 or not math.isfinite(total_value):
        raise ValueError(
            "Total annual consumption value must be positive and finite."
        )

    cumulative_percentage = 0.0

    for item in results:
        percentage = (
            item["annual_value"] / total_value
        ) * 100

        if item["annual_value"] == 0:
            category = "C"
        elif cumulative_percentage < 80:
            category = "A"
        elif cumulative_percentage < 95:
            category = "B"
        else:
            category = "C"

        cumulative_percentage = min(
            100.0,
            cumulative_percentage + percentage
        )

        item["percentage"] = percentage
        item["cumulative_percentage"] = cumulative_percentage
        item["category"] = category

    return results


def load_products(filename):
    """Load and validate product data from a CSV file."""

    required_columns = {
        "product_id",
        "product_name",
        "annual_demand",
        "unit_cost",
    }

    return load_validated_csv(
        filename,
        required_columns
    )


def main():
    """Run ABC analysis using a CSV dataset."""

    print("ABC Inventory Analysis")
    print("----------------------")

    try:
        filename = input(
            "Enter CSV filename: "
        ).strip().strip('"')

        if not filename:
            raise ValueError("A CSV filename is required.")

        products = load_products(Path(filename))
        results = calculate_abc_analysis(products)

        print("\n--- ABC Analysis Results ---")

        print(
            f"{'Product ID':<12}"
            f"{'Annual Value':>16}"
            f"{'Value %':>12}"
            f"{'Cumulative %':>16}"
            f"{'Class':>8}"
        )

        print("-" * 64)

        for item in results:
            print(
                f"{item['product_id']:<12}"
                f"{item['annual_value']:>16,.2f}"
                f"{item['percentage']:>12.2f}"
                f"{item['cumulative_percentage']:>16.2f}"
                f"{item['category']:>8}"
            )

        print("\n--- Category Summary ---")

        for category in ("A", "B", "C"):
            items = [
                item for item in results
                if item["category"] == category
            ]

            value = math.fsum(
                item["annual_value"] for item in items
            )

            percentage = math.fsum(
                item["percentage"] for item in items
            )

            print(
                f"Category {category}: "
                f"{len(items)} products | "
                f"Value: {value:,.2f} | "
                f"Value share: {percentage:.2f}%"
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
