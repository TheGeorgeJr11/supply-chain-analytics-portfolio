"""Supplier performance analysis and weighted evaluation."""

import csv
import math
from pathlib import Path

from csv_utils import load_validated_csv


REQUIRED_COLUMNS = (
    "supplier_id",
    "supplier_name",
    "unit_cost",
    "orders_placed",
    "orders_delivered",
    "on_time_deliveries",
    "units_received",
    "defective_units",
    "average_lead_time_days",
)

DEFAULT_WEIGHTS = {
    "cost": 30,
    "delivery": 25,
    "quality": 25,
    "lead_time": 10,
    "fulfilment": 10,
}


def normalise_weights(weights):
    """Validate and normalise supplier evaluation weights."""

    if set(weights) != set(DEFAULT_WEIGHTS):
        raise ValueError(
            "Weights must include all five evaluation criteria."
        )

    values = {
        key: float(value)
        for key, value in weights.items()
    }

    if not all(
        math.isfinite(value) and value >= 0
        for value in values.values()
    ):
        raise ValueError(
            "Weights must be finite and non-negative."
        )

    total = math.fsum(values.values())

    if total <= 0 or not math.isfinite(total):
        raise ValueError(
            "Total weight must be positive and finite."
        )

    return {
        key: value / total
        for key, value in values.items()
    }


def calculate_supplier_analysis(records, weights=None):
    """Calculate and rank weighted supplier performance."""

    if not records:
        raise ValueError(
            "At least one supplier is required."
        )

    weights = normalise_weights(
        DEFAULT_WEIGHTS if weights is None else weights
    )

    suppliers = []
    seen_ids = set()

    for record in records:

        supplier_id = str(
            record["supplier_id"] or ""
        ).strip()

        supplier_name = str(
            record["supplier_name"] or ""
        ).strip()

        if not supplier_id or not supplier_name:
            raise ValueError(
                "Supplier ID and name are required."
            )

        if supplier_id in seen_ids:
            raise ValueError(
                f"Duplicate supplier ID: {supplier_id}"
            )

        seen_ids.add(supplier_id)

        values = {}

        for column in REQUIRED_COLUMNS[2:]:

            value = float(record[column])

            if not math.isfinite(value) or value < 0:
                raise ValueError(
                    f"{column} must be finite and non-negative."
                )

            values[column] = value

        count_columns = (
            "orders_placed",
            "orders_delivered",
            "on_time_deliveries",
            "units_received",
            "defective_units",
        )

        for column in count_columns:

            if not values[column].is_integer():
                raise ValueError(
                    f"{column} must be a whole number."
                )

        if values["unit_cost"] <= 0:
            raise ValueError(
                "Unit cost must be positive."
            )

        if values["average_lead_time_days"] <= 0:
            raise ValueError(
                "Average lead time must be positive."
            )

        if values["orders_placed"] <= 0:
            raise ValueError(
                "Orders placed must be positive."
            )

        if values["orders_delivered"] <= 0:
            raise ValueError(
                "Orders delivered must be positive."
            )

        if values["units_received"] <= 0:
            raise ValueError(
                "Units received must be positive."
            )

        if (
            values["orders_delivered"]
            > values["orders_placed"]
        ):
            raise ValueError(
                "Delivered orders cannot exceed orders placed."
            )

        if (
            values["on_time_deliveries"]
            > values["orders_delivered"]
        ):
            raise ValueError(
                "On-time deliveries cannot exceed delivered orders."
            )

        if (
            values["defective_units"]
            > values["units_received"]
        ):
            raise ValueError(
                "Defective units cannot exceed units received."
            )

        delivery_rate = (
            values["on_time_deliveries"]
            / values["orders_delivered"]
        ) * 100

        quality_rate = (
            (
                values["units_received"]
                - values["defective_units"]
            )
            / values["units_received"]
        ) * 100

        fulfilment_rate = (
            values["orders_delivered"]
            / values["orders_placed"]
        ) * 100

        suppliers.append({
            "supplier_id": supplier_id,
            "supplier_name": supplier_name,
            **values,
            "delivery_rate": delivery_rate,
            "quality_rate": quality_rate,
            "fulfilment_rate": fulfilment_rate,
        })

    minimum_cost = min(
        supplier["unit_cost"]
        for supplier in suppliers
    )

    minimum_lead_time = min(
        supplier["average_lead_time_days"]
        for supplier in suppliers
    )

    for supplier in suppliers:

        cost_score = (
            minimum_cost / supplier["unit_cost"]
        ) * 100

        lead_time_score = (
            minimum_lead_time
            / supplier["average_lead_time_days"]
        ) * 100

        scores = {
            "cost": cost_score,
            "delivery": supplier["delivery_rate"],
            "quality": supplier["quality_rate"],
            "lead_time": lead_time_score,
            "fulfilment": supplier["fulfilment_rate"],
        }

        weighted_score = math.fsum(
            scores[criterion] * weights[criterion]
            for criterion in weights
        )

        supplier["criterion_scores"] = scores

        supplier["weighted_score"] = min(
            100.0, weighted_score
        )

    suppliers.sort(
        key=lambda supplier: (
            -supplier["weighted_score"],
            supplier["supplier_id"]
        )
    )

    for rank, supplier in enumerate(
        suppliers, start=1
    ):
        supplier["rank"] = rank

    return {
        "suppliers_analysed": len(suppliers),
        "weights": weights,
        "suppliers": suppliers,
        "recommended_supplier": suppliers[0],
    }


def load_supplier_data(filename):
    """Load and validate supplier performance CSV records."""

    return load_validated_csv(
        filename,
        REQUIRED_COLUMNS
    )


def main():
    """Run supplier performance analysis."""

    print("Supplier Performance Analysis")
    print("-----------------------------")

    try:
        filename = input(
            "Enter CSV filename: "
        ).strip().strip('"')

        if not filename:
            raise ValueError(
                "A CSV filename is required."
            )

        print("\nDefault evaluation weights:")

        for criterion, weight in DEFAULT_WEIGHTS.items():
            print(f"{criterion}: {weight}%")

        choice = input(
            "\nUse default weights? (y/n): "
        ).strip().lower()

        if choice in ("y", "yes"):
            weights = DEFAULT_WEIGHTS

        elif choice in ("n", "no"):

            weights = {}

            for criterion in DEFAULT_WEIGHTS:
                weights[criterion] = float(input(
                    f"Enter weight for {criterion}: "
                ))

        else:
            raise ValueError(
                "Please enter y or n."
            )

        records = load_supplier_data(Path(filename))

        results = calculate_supplier_analysis(
            records, weights
        )

        print("\n--- Evaluation Summary ---")

        print(
            f"Suppliers analysed: "
            f"{results['suppliers_analysed']}"
        )

        print("\nNormalised weights:")

        for criterion, weight in results["weights"].items():
            print(f"{criterion}: {weight * 100:.2f}%")

        print("\n--- Supplier Performance Rankings ---")

        print(
            f"{'Rank':<6}"
            f"{'Supplier ID':<14}"
            f"{'Cost':>10}"
            f"{'Delivery':>11}"
            f"{'Quality':>11}"
            f"{'Lead Time':>12}"
            f"{'Fulfilment':>12}"
            f"{'Score':>10}"
        )

        print("-" * 86)

        for supplier in results["suppliers"]:

            scores = supplier["criterion_scores"]

            print(
                f"{supplier['rank']:<6}"
                f"{supplier['supplier_id']:<14}"
                f"{scores['cost']:>10.2f}"
                f"{scores['delivery']:>11.2f}"
                f"{scores['quality']:>11.2f}"
                f"{scores['lead_time']:>12.2f}"
                f"{scores['fulfilment']:>12.2f}"
                f"{supplier['weighted_score']:>10.2f}"
            )

        best = results["recommended_supplier"]

        print("\n--- Highest-Ranked Supplier ---")

        print(
            f"Supplier: {best['supplier_name']}"
        )

        print(
            f"Supplier ID: {best['supplier_id']}"
        )

        print(
            f"Weighted score: "
            f"{best['weighted_score']:.2f}/100"
        )

        print(
            f"Unit cost: {best['unit_cost']:,.2f}"
        )

        print(
            f"On-time delivery rate: "
            f"{best['delivery_rate']:.2f}%"
        )

        print(
            f"Quality rate: "
            f"{best['quality_rate']:.2f}%"
        )

        print(
            f"Average lead time: "
            f"{best['average_lead_time_days']:.2f} days"
        )

        print(
            f"Order fulfilment rate: "
            f"{best['fulfilment_rate']:.2f}%"
        )

        print(
            "\nThis ranking supports procurement decisions "
            "but does not replace supplier due diligence."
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
