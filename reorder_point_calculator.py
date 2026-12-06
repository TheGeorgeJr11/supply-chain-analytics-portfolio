"""Reorder point and inventory replenishment calculator."""

import math


def calculate_reorder_point(
    average_daily_demand,
    lead_time,
    safety_stock,
    stock_on_hand,
    incoming_stock,
    backorders
):
    """Calculate reorder point and replenishment status."""

    inputs = (
        average_daily_demand,
        lead_time,
        safety_stock,
        stock_on_hand,
        incoming_stock,
        backorders
    )

    if not all(math.isfinite(value) for value in inputs):
        raise ValueError("All inputs must be finite numbers.")

    if average_daily_demand <= 0:
        raise ValueError("Average daily demand must be positive.")

    if lead_time <= 0:
        raise ValueError("Lead time must be positive.")

    if any(value < 0 for value in inputs[2:]):
        raise ValueError("Inventory quantities cannot be negative.")

    expected_demand = average_daily_demand * lead_time

    reorder_point = expected_demand + safety_stock

    inventory_position = stock_on_hand + incoming_stock - backorders

    if not all(
        math.isfinite(value)
        for value in (
            expected_demand,
            reorder_point,
            inventory_position
        )
    ):
        raise ValueError("Inputs exceed the supported calculation range.")

    if expected_demand <= 0:
        raise ValueError("Inputs exceed the supported calculation range.")

    recommended_reorder_point = math.ceil(reorder_point)

    inventory_gap = inventory_position - recommended_reorder_point

    if not math.isfinite(inventory_gap):
        raise ValueError("Inputs exceed the supported calculation range.")

    reorder_required = inventory_gap <= 0

    return {
        "expected_demand": expected_demand,
        "reorder_point": reorder_point,
        "recommended_reorder_point": recommended_reorder_point,
        "inventory_position": inventory_position,
        "inventory_gap": inventory_gap,
        "reorder_required": reorder_required,
    }


def main():
    """Run the interactive reorder point calculator."""

    print("Reorder Point Calculator")
    print("------------------------")

    try:
        average_daily_demand = float(
            input("Enter average daily demand (units): ")
        )

        lead_time = float(
            input("Enter supplier lead time (days): ")
        )

        safety_stock = float(
            input("Enter safety stock (units): ")
        )

        stock_on_hand = float(
            input("Enter current stock on hand (units): ")
        )

        incoming_stock = float(
            input("Enter incoming stock (units): ")
        )

        backorders = float(
            input("Enter outstanding backorders (units): ")
        )

    except ValueError:
        print("Error: Please enter valid numerical values.")
        return

    try:
        results = calculate_reorder_point(
            average_daily_demand,
            lead_time,
            safety_stock,
            stock_on_hand,
            incoming_stock,
            backorders
        )

        print("\n--- Analysis Results ---")

        print(
            f"Expected lead-time demand: "
            f"{results['expected_demand']:,.2f} units"
        )

        print(
            f"Recommended reorder point: "
            f"{results['recommended_reorder_point']:,} units"
        )

        print(
            f"Inventory position: "
            f"{results['inventory_position']:,.2f} units"
        )

        print(
            f"Inventory gap: "
            f"{results['inventory_gap']:,.2f} units"
        )

        if results["reorder_required"]:
            print("Recommendation: REORDER NOW")
        else:
            print("Recommendation: NO REORDER REQUIRED")

    except (ValueError, OverflowError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()