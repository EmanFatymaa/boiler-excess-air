import pandas as pd
from losses import compute_losses


def validate_excess_values(excess_values):

    values = list(excess_values)

    if not values:
        raise ValueError("No excess air values given")

    if any(not 0 <= ea <= 100 for ea in values):
        raise ValueError("Excess air must be between 0 and 100")

    return values


def sweep(fuel, t_stack, t_air, radiation_pct=0.0, co_params=None,
          excess_values=range(0, 101)):

    rows = []

    for ea in validate_excess_values(excess_values):

        r = compute_losses(fuel, ea, t_stack, t_air,
                           radiation_pct, co_params)

        r["excess_air"] = ea

        rows.append(r)

    return pd.DataFrame(rows)


def find_optimum(table):

    if table.empty:
        raise ValueError("Sweep table is empty")

    rows = table.to_dict("records")

    best = max(rows, key=lambda r: r["efficiency"])

    return best


def find_baseline(table, baseline_ea):

    if table.empty:
        raise ValueError("Sweep table is empty")

    rows = table.to_dict("records")

    nearest = min(rows, key=lambda r: abs(r["excess_air"] - baseline_ea))

    return nearest


def compare_with_baseline(table, baseline_ea):

    optimum = find_optimum(table)

    baseline = find_baseline(table, baseline_ea)

    return {
        "Baseline Excess Air (%)": baseline["excess_air"],
        "Baseline Efficiency (%)": baseline["efficiency"],
        "Optimum Excess Air (%)": optimum["excess_air"],
        "Optimum Efficiency (%)": optimum["efficiency"],
        "Efficiency Gain (%)": optimum["efficiency"] - baseline["efficiency"]
    }


def save_table(table, filename="sweep_results.csv"):

    table.to_csv(filename, index=False)


def print_summary(result):

    print("Optimisation Summary")
    print("-" * 36)

    for name, value in result.items():

        print(f"{name:<26}{value:>10.2f}")
