
import pandas as pd
from stoichiometry import combustion_products
from optimiser import sweep, find_optimum
from losses import flue_gas


def calculate_savings(fuel, steam_load, fuel_price,
                      baseline_efficiency, optimum_efficiency,
                      hours=8000):

    if steam_load <= 0 or fuel_price < 0 or hours <= 0:
        raise ValueError("Invalid load, price or operating hours")

    if not (0 < baseline_efficiency <= 100):
        raise ValueError("Invalid baseline efficiency")

    if not (0 < optimum_efficiency <= 100):
        raise ValueError("Invalid optimum efficiency")

    HHV = flue_gas(fuel, 0)[2]

    if HHV <= 0:
        raise ValueError("Fuel heating value must be positive")

    baseline_fuel = steam_load / (
        (baseline_efficiency / 100) * HHV
    )

    optimum_fuel = steam_load / (
        (optimum_efficiency / 100) * HHV
    )

    fuel_saved = baseline_fuel - optimum_fuel

    fuel_saved_m3 = fuel_saved * 3600 * hours * 0.022414

    cost_saved = fuel_saved_m3 * fuel_price

    products = combustion_products(fuel, 0)
    co2_per_mole = products["CO2"]

    co2_saved = (
        fuel_saved * 3600 * hours *
        co2_per_mole * 44.01 / 1000
    )

    return {
        "Fuel Saved (m3/year)": fuel_saved_m3,
        "Annual Cost Saved": cost_saved,
        "CO2 Saved (kg/year)": co2_saved
    }


def sensitivity_study(fuel, t_stack, t_air, steam_load,
                      fuel_price, baseline_ea):

    results = []

    for stack_temp in [t_stack - 20, t_stack, t_stack + 20]:

        for air_temp in [t_air - 10, t_air, t_air + 10]:

            table = sweep(fuel, stack_temp, air_temp)

            if table.empty:
                raise ValueError("Sensitivity table is empty")

            optimum = find_optimum(table)

            baseline = table.iloc[
                (table["excess_air"] - baseline_ea)
                .abs().argmin()
            ]

            savings = calculate_savings(
                fuel,
                steam_load,
                fuel_price,
                baseline["efficiency"],
                optimum["efficiency"]
            )

            results.append({
                "Stack Temperature": stack_temp,
                "Air Temperature": air_temp,
                "Optimum Excess Air (%)": optimum["excess_air"],
                "Optimum Efficiency (%)": optimum["efficiency"],
                "Annual Fuel Saved (m3)": savings["Fuel Saved (m3/year)"],
                "Annual Cost Saved": savings["Annual Cost Saved"],
                "CO2 Saved (kg)": savings["CO2 Saved (kg/year)"]
            })

    return pd.DataFrame(results)
