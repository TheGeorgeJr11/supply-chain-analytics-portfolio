"""Economic Order Quantity (EOQ) calculator."""

import math


def calculate_eoq(annual_demand, ordering_cost, holding_cost):
    """Calculate EOQ and related inventory metrics."""

    inputs = (annual_demand, ordering_cost, holding_cost)

    if not all(math.isfinite(value) and value > 0 for value in inputs):
        raise ValueError("All inputs must be positive, finite numbers.")

    eoq = math.sqrt(
        (2 * annual_demand * ordering_cost) / holding_cost
    )

    if not math.isfinite(eoq) or eoq <= 0:
        raise ValueError("Inputs exceed the supported calculation range.")

    orders_per_year = annual_demand / eoq
    average_inventory = eoq / 2

    annual_ordering_cost = orders_per_year * ordering_cost
    annual_holding_cost = average_inventory * holding_cost
    total_cost = annual_ordering_cost + annual_holding_cost

    results = {
        "eoq": eoq,
        "orders_per_year": orders_per_year,
        "average_inventory": average_inventory,
        "annual_ordering_cost": annual_ordering_cost,
        "annual_holding_cost": annual_holding_cost,
        "total_cost": total_cost,
    }

    if not all(
        math.isfinite(value) and value > 0
        for value in results.values()
    ):
        raise ValueError("Inputs exceed the supported calculation range.")

    return results


def main():
    """Run the interactive EOQ calculator."""

    print("Economic Order Quantity Calculator")
    print("----------------------------------")

    try:
        annual_demand = float(input("Enter annual demand (units): "))
        ordering_cost = float(input("Enter ordering cost per order: "))
        holding_cost = float(input("Enter annual holding cost per unit: "))

    except ValueError:
        print("Error: Please enter valid numerical values.")
        return

    try:
        results = calculate_eoq(
            annual_demand,
            ordering_cost,
            holding_cost
        )

        print("\n--- Analysis Results ---")
        print(f"Optimal order quantity: {results['eoq']:,.2f} units")
        print(f"Orders per year: {results['orders_per_year']:,.2f}")
        print(f"Average inventory: {results['average_inventory']:,.2f} units")
        print(f"Annual ordering cost: {results['annual_ordering_cost']:,.2f}")
        print(f"Annual holding cost: {results['annual_holding_cost']:,.2f}")
        print(f"Total relevant annual cost: {results['total_cost']:,.2f}")

    except (ValueError, OverflowError, ZeroDivisionError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
