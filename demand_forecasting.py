"""Demand forecasting and historical forecast accuracy analysis."""

import csv
import math
from calendar import monthrange
from datetime import date
from pathlib import Path

from csv_utils import load_validated_csv


REQUIRED_COLUMNS = ("date", "demand")


def validate_forecast_periods(dates):
    """Validate consecutive daily, weekly or monthly periods."""

    if len(dates) < 2:
        return

    intervals = [
        (current - previous).days
        for previous, current in zip(dates, dates[1:])
    ]

    if all(interval == 1 for interval in intervals):
        return

    if all(interval == 7 for interval in intervals):
        return

    month_numbers = [
        period.year * 12 + period.month
        for period in dates
    ]

    consecutive_months = all(
        current - previous == 1
        for previous, current in zip(
            month_numbers, month_numbers[1:]
        )
    )

    same_day_of_month = all(
        period.day == dates[0].day
        for period in dates
    )

    month_end_dates = all(
        period.day == monthrange(
            period.year, period.month
        )[1]
        for period in dates
    )

    if consecutive_months and (
        same_day_of_month or month_end_dates
    ):
        return

    raise ValueError(
        "Historical demand periods must be consecutive "
        "daily, weekly or monthly dates without missing periods."
    )


def calculate_forecast_accuracy(actuals, forecasts):
    """Calculate forecast accuracy metrics."""

    if not actuals or len(actuals) != len(forecasts):
        raise ValueError(
            "Actuals and forecasts must have equal, non-zero lengths."
        )

    actuals = [float(value) for value in actuals]
    forecasts = [float(value) for value in forecasts]

    if not all(
        math.isfinite(value) and value >= 0
        for value in actuals + forecasts
    ):
        raise ValueError(
            "Actuals and forecasts must be finite and non-negative."
        )

    errors = [
        forecast - actual
        for actual, forecast in zip(actuals, forecasts)
    ]

    count = len(errors)

    mae = math.fsum(
        abs(error) for error in errors
    ) / count

    rmse = math.sqrt(
        math.fsum(
            error ** 2 for error in errors
        ) / count
    )

    percentage_errors = [
        abs((forecast - actual) / actual) * 100
        for actual, forecast in zip(actuals, forecasts)
        if actual != 0
    ]

    mape = (
        math.fsum(percentage_errors)
        / len(percentage_errors)
        if percentage_errors
        else None
    )

    bias = math.fsum(errors) / count

    metrics = {
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "bias": bias,
    }

    if not all(
        value is None or math.isfinite(value)
        for value in metrics.values()
    ):
        raise ValueError(
            "Forecast metrics exceed supported numerical range."
        )

    return metrics


def calculate_demand_forecasts(
    records,
    window=3,
    alpha=0.3
):
    """Compare three demand forecasting methods."""

    if (
        isinstance(window, bool)
        or not isinstance(window, int)
        or window < 1
    ):
        raise ValueError(
            "Moving average window must be a positive integer."
        )

    alpha = float(alpha)

    if not math.isfinite(alpha) or not 0 < alpha <= 1:
        raise ValueError(
            "Alpha must be greater than 0 and at most 1."
        )

    if len(records) < window + 1:
        raise ValueError(
            "Insufficient historical demand records."
        )

    history = []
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

        demand = float(record["demand"])

        if not math.isfinite(demand) or demand < 0:
            raise ValueError(
                "Demand must be finite and non-negative."
            )

        history.append((record_date, demand))

    history.sort(key=lambda item: item[0])

    dates = [item[0] for item in history]
    demands = [item[1] for item in history]

    validate_forecast_periods(dates)

    naive_forecasts = [None] * len(demands)
    moving_average_forecasts = [None] * len(demands)
    smoothing_forecasts = [None] * len(demands)

    smoothed_level = demands[0]

    for index in range(1, len(demands)):

        naive_forecasts[index] = demands[index - 1]

        smoothing_forecasts[index] = smoothed_level

        if index >= window:

            moving_average_forecasts[index] = (
                math.fsum(
                    demands[index - window:index]
                ) / window
            )

        smoothed_level = (
            alpha * demands[index]
            + (1 - alpha) * smoothed_level
        )

    next_forecasts = {
        "Naive": demands[-1],

        "Moving Average": (
            math.fsum(demands[-window:]) / window
        ),

        "Exponential Smoothing": smoothed_level,
    }

    methods = {
        "Naive": naive_forecasts,
        "Moving Average": moving_average_forecasts,
        "Exponential Smoothing": smoothing_forecasts,
    }

    actuals = demands[window:]

    accuracy = {}

    for method, forecasts in methods.items():

        accuracy[method] = calculate_forecast_accuracy(
            actuals,
            forecasts[window:]
        )

    if not all(
        math.isfinite(value)
        for value in next_forecasts.values()
    ):
        raise ValueError(
            "Forecast exceeds supported numerical range."
        )

    best_method = min(
        accuracy,
        key=lambda method: accuracy[method]["mae"]
    )

    return {
        "periods_analysed": len(demands),
        "evaluation_periods": len(actuals),
        "dates": dates,
        "actual_demand": demands,
        "historical_forecasts": methods,
        "next_forecasts": next_forecasts,
        "accuracy": accuracy,
        "best_method": best_method,
        "recommended_forecast": next_forecasts[best_method],
        "window": window,
        "alpha": alpha,
    }


def load_demand_data(filename):
    """Load and validate historical demand CSV records."""

    return load_validated_csv(
        filename,
        REQUIRED_COLUMNS
    )


def format_metric(value, suffix=""):
    """Format a forecast metric or unavailable value."""

    if value is None:
        return "N/A"

    return f"{value:,.2f}{suffix}"


def main():
    """Run demand forecasting analysis."""

    print("Demand Forecasting Analysis")
    print("---------------------------")

    try:
        filename = input(
            "Enter CSV filename: "
        ).strip().strip('"')

        if not filename:
            raise ValueError("A CSV filename is required.")

        window = int(input(
            "Moving average window (e.g. 3): "
        ))

        alpha = float(input(
            "Smoothing alpha (e.g. 0.3): "
        ))

        records = load_demand_data(Path(filename))

        results = calculate_demand_forecasts(
            records,
            window,
            alpha
        )

        print("\n--- Forecasting Summary ---")

        print(
            f"Historical periods: "
            f"{results['periods_analysed']}"
        )

        print(
            f"Evaluation periods: "
            f"{results['evaluation_periods']}"
        )

        print(
            f"Moving average window: "
            f"{results['window']}"
        )

        print(
            f"Smoothing alpha: "
            f"{results['alpha']}"
        )

        print("\n--- Forecast Accuracy ---")

        for method, metrics in results["accuracy"].items():

            print(f"\n{method}")

            print("MAE: " + format_metric(metrics["mae"]))
            print("RMSE: " + format_metric(metrics["rmse"]))
            print("MAPE: " + format_metric(
                metrics["mape"], "%"
            ))
            print("Bias: " + format_metric(metrics["bias"]))

        print("\n--- Next Period Forecasts ---")

        for method, forecast in (
            results["next_forecasts"].items()
        ):
            print(f"{method}: {forecast:,.2f} units")

        print("\n--- Recommended Forecast ---")

        print(
            f"Best historical method (lowest MAE): "
            f"{results['best_method']}"
        )

        print(
            f"Next period forecast: "
            f"{results['recommended_forecast']:,.2f} units"
        )

        print(
            "\nHistorical accuracy does not guarantee "
            "future forecasting performance."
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
