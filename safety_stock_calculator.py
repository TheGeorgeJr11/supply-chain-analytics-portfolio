"""Safety stock calculator for variable demand and fixed lead time."""

import math
from statistics import NormalDist


def calculate_safety_stock(
    average_daily_demand,
    demand_std_dev,
    lead_time,
    service_level
):
    """Calculate safety stock and indicative reorder point."""

    inputs = (
        average_daily_demand,
        demand_std_dev,
        lead_time,
        service_level
    )

    if not all(math.isfinite(value) for value in inputs):
        raise ValueError("All inputs must be finite numbers.")

    if average_daily_demand <= 0:
        raise ValueError("Average daily demand must be positive.")

    if demand_std_dev < 0:
        raise ValueError("Demand standard deviation cannot be negative.")

    if lead_time <= 0:
        raise ValueError("Lead time must be positive.")

    if not 50 <= service_level < 100:
        raise ValueError("Service level must be from 50% to below 100%.")

    z_score = NormalDist().inv_cdf(service_level / 100)

    safety_stock = (
        z_score * demand_std_dev * math.sqrt(lead_time)
    )

    expected_demand = average_daily_demand * lead_time
    reorder_point = expected_demand + safety_stock

    if not all(
        math.isfinite(value)
        for value in (safety_stock, expected_demand, reorder_point)
    ):
        raise ValueError("Inputs exceed the supported calculation range.")

    if expected_demand <= 0:
        raise ValueError("Inputs exceed the supported calculation range.")

    return {
        "service_level": service_level,
        "z_score": z_score,
        "expected_demand": expected_demand,
        "safety_stock": safety_stock,
        "recommended_safety_stock": math.ceil(safety_stock),
        "reorder_point": reorder_point,
        "recommended_reorder_point": math.ceil(reorder_point),
    }


def main():
    """Run the interactive safety stock calculator."""

    print("Safety Stock Calculator")
    print("-----------------------")

    try:
        average_daily_demand = float(
            input("Enter average daily demand (units): ")
        )

        demand_std_dev = float(
            input("Enter daily demand standard deviation: ")
        )

        lead_time = float(
            input("Enter supplier lead time (days): ")
        )

        service_level = float(
            input("Enter target service level (%): ")
        )

    except ValueError:
        print("Error: Please enter valid numerical values.")
        return

    try:
        results = calculate_safety_stock(
            average_daily_demand,
            demand_std_dev,
            lead_time,
            service_level
        )

        print("\n--- Analysis Results ---")
        print(f"Target service level: {results['service_level']:.2f}%")
        print(f"Z-score: {results['z_score']:.4f}")
        print(f"Expected lead-time demand: {results['expected_demand']:,.2f} units")
        print(f"Calculated safety stock: {results['safety_stock']:,.2f} units")
        print(f"Recommended safety stock: {results['recommended_safety_stock']:,} units")
        print(f"Recommended reorder point: {results['recommended_reorder_point']:,} units")

    except (ValueError, OverflowError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
