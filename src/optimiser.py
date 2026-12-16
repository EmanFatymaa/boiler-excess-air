import pandas as pd
from losses import compute_losses


def sweep(fuel, t_stack, t_air, radiation_pct=0.0, co_params=None,
          excess_values=range(0, 51)):
    rows = []
    for ea in excess_values:
        r = compute_losses(fuel, ea, t_stack, t_air, radiation_pct, co_params)
        r["excess_air"] = ea
        rows.append(r)
    return pd.DataFrame(rows)


def find_optimum(table):
    rows = table.to_dict("records")
    best = max(rows, key=lambda r: r["efficiency"])
    return best
