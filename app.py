"""Web page for the boiler project. Run: streamlit run app.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from optimiser import sweep, find_optimum, find_baseline
from savings import calculate_savings
from stoichiometry import fuel

st.title("Boiler Excess Air Optimizer")
st.caption("CHE-226 · Natural gas boiler")

t_stack = st.number_input("Stack temperature (°C)", value=200.0, max_value=600.0)
t_air = st.number_input("Air temperature (°C)", value=25.0, min_value=-50.0)
base_ea = st.number_input("Present excess air (%)", value=30, min_value=0, max_value=100)
load = st.number_input("Steam load (kJ/s)", value=1000.0, min_value=1.0)
price = st.number_input("Fuel price (per m³)", value=50.0, min_value=0.0)

if t_stack <= t_air:
    st.error("Stack temperature must be above air temperature.")
    st.stop()

table = sweep(fuel, t_stack, t_air)
best = find_optimum(table)
base = find_baseline(table, base_ea)
saved = calculate_savings(fuel, load, price, base["efficiency"], best["efficiency"])

a, b, c = st.columns(3)
a.metric("Present efficiency", f"{base['efficiency']:.2f}%")
b.metric("Optimum excess air", f"{best['excess_air']:.0f}%")
c.metric("Optimum efficiency", f"{best['efficiency']:.2f}%")

a, b, c = st.columns(3)
a.metric("Gas saved per year", f"{saved['Fuel Saved (m3/year)']:,.0f} m³")
b.metric("CO₂ saved per year", f"{saved['CO2 Saved (kg/year)'] / 1000:,.1f} t")
c.metric("Cost saved per year", f"{saved['Annual Cost Saved']:,.0f}")

if base_ea < best["excess_air"]:
    st.warning("Present excess air is below the optimum: increase air.")

st.subheader("Efficiency vs excess air")
fig, ax = plt.subplots()
ax.plot(table["excess_air"], table["efficiency"])
ax.axvline(best["excess_air"], linestyle="--", label="optimum")
ax.axvline(base_ea, color="grey", linestyle=":", label="present")
ax.set_xlabel("Excess air (%)")
ax.set_ylabel("Efficiency (%)")
ax.legend()
st.pyplot(fig)

st.subheader("Where the heat is lost (%)")
keys = ["stack_loss", "moisture_loss", "co_loss"]
st.table(pd.DataFrame(
    {"Present": [base[k] for k in keys], "Optimum": [best[k] for k in keys]},
    index=["Hot flue gas", "Water vapour", "Unburnt CO"],
).round(2))

st.caption("8,000 operating hours per year. Radiation loss is taken as zero. "
           "The CO curve is an assumption, so the optimum is indicative.")
