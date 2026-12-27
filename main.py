import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import pandas as pd
import matplotlib.pyplot as plt

from stoichiometry import fuel, validate_fuel, combustion_products
from optimiser import sweep, find_optimum
from savings import calculate_savings, sensitivity_study


def main():
    validate_fuel(fuel)

    t_stack = float(input("Stack temperature (°C): "))
    t_air = float(input("Air temperature (°C): "))
    steam_load = float(input("Steam load (kJ/s): "))
    fuel_price = float(input("Fuel price (per m³): "))
    baseline_ea = float(input("Baseline excess air (%): "))

    results = sweep(fuel, t_stack, t_air)
    optimum = find_optimum(results)
    baseline = results.iloc[
        (results["excess_air"] - baseline_ea).abs().argmin()
    ]

    savings = calculate_savings(
        fuel, steam_load, fuel_price,
        baseline["efficiency"], optimum["efficiency"]
    )

    products = combustion_products(fuel, optimum["excess_air"])
    flue_gas = pd.DataFrame(products.items(), columns=["Gas", "Moles"])

    sensitivity = sensitivity_study(
        fuel, t_stack, t_air, steam_load, fuel_price, baseline_ea
    )

    results.to_csv("results.csv", index=False)
    flue_gas.to_csv("flue_gas.csv", index=False)
    sensitivity.to_csv("sensitivity.csv", index=False)

    plt.plot(results["excess_air"], results["efficiency"])
    plt.axvline(optimum["excess_air"], linestyle="--")
    plt.xlabel("Excess Air (%)")
    plt.ylabel("Efficiency (%)")
    plt.title("Boiler Efficiency vs Excess Air")
    plt.savefig("efficiency.png")
    plt.show()

    print("\nOPTIMUM RESULTS")
    print(f"Excess Air: {optimum['excess_air']}%")
    print(f"Efficiency: {optimum['efficiency']:.2f}%")
    print("\nSAVINGS")
    print(savings)


if __name__ == "__main__":
    main()
