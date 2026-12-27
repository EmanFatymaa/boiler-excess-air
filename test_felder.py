"""Validation against Felder & Rousseau, 3rd ed., Section 4.8.
Run from the repo folder:  python tests/test_felder.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from stoichiometry import AIR_RATIO, combustion_products
from flue_gas import calculate_flue_gas


def check(name, ours, book, tol):
    diff = abs(ours - book) / book * 100
    status = "PASS" if diff <= tol else "FAIL"
    print(f"{name:<20}{ours:>10.2f}{book:>10.2f}{diff:>9.2f}%  {status}")
    return status == "PASS"


print(f"\n{'Quantity':<20}{'Code':>10}{'Book':>10}{'Diff':>10}")
results = []

# Example 4.8-2: 100 mol/h butane, 5000 mol/h air
# C4H10 + 6.5 O2 -> 4 CO2 + 5 H2O
air_theoretical = 100 * 6.5 * (1 + AIR_RATIO)
excess = (5000 - air_theoretical) / air_theoretical * 100
results.append(check("4.8-2 excess air %", excess, 61.6, 0.5))

# Example 4.8-3: 100 mol ethane, 50% excess air,
# 90% conversion, 25% of reacted ethane forms CO
ethane = {"CH4": 0, "C2H6": 1, "C3H8": 0, "N2": 0, "CO2": 0}
feed, reacted = 100, 90

# Air is based on all ethane fed, so it is higher relative to reacted ethane
excess_on_reacted = (feed * 1.5 / reacted - 1) * 100
per_mol = combustion_products(ethane, excess_on_reacted, co_carbon_fraction=0.25)

moles = {gas: n * reacted for gas, n in per_mol.items()}
moles["C2H6"] = feed - reacted

book = {"C2H6": 10, "O2": 232, "N2": 1974, "CO": 45, "CO2": 135, "H2O": 270}
for gas, value in book.items():
    results.append(check(f"4.8-3 {gas} mol", moles[gas], value, 0.5))

dry = calculate_flue_gas(moles)["dry_pct"]
print("\nDry basis mol %:", {g: round(float(v), 2) for g, v in dry.items()})
print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
