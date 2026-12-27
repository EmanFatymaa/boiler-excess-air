"""
losses.py - CHE-226 Fall 2026 - Optimum Excess Air for a Natural Gas Boiler
Module 3: stack, moisture and CO losses using Cp data.

Required interface (called by optimiser.sweep):
    compute_losses(fuel, excess_air, t_stack, t_air, radiation_pct, co_params) -> dict
    Returned dict MUST include key "efficiency" (used by optimiser.find_optimum).
    optimiser adds "excess_air" itself.

Refs: [1] Felder & Rousseau 3rd ed. Sec 4.8 (Ex 4.8-2 / 4.8-3)
      [2] DOE Steam Tip Sheet #4 (HHV efficiency vs excess air)
      [3] EPA Boiler Tune-up Guide (CO vs excess air shape)
      [4] NIST-JANAF / NIST WebBook: Cp and HHV data
"""
import math

# HHV kJ/mol [4] and atoms: C, H
FUEL = {"CH4": (1, 4, 890.3), "C2H6": (2, 6, 1559.7),
        "C3H8": (3, 8, 2219.2), "N2": (0, 0, 0.0),
        "CO2": (1, 0, 0.0), "O2": (0, 0, 0.0)}

# Cp = a + b*T(K), kJ/(mol.K), fitted to NIST-JANAF over 25-300 C [4]
CP = {"CO2": (0.0292, 3.0e-5), "H2O": (0.0323, 6.0e-6),
      "N2": (0.0289, 1.0e-6), "O2": (0.0278, 6.5e-6),
      "CO": (0.0289, 0.7e-6)}

H_VAP = 40.65        # kJ/mol latent heat of water at 100 C
CO_TO_CO2 = 283.0    # kJ/mol CO -> CO2 (NIST)
AIR_RATIO = 3.76     # mol N2 per mol O2 in air


def _cp(s, Tm):
    a, b = CP[s]
    return a + b * Tm


def flue_gas(fuel, ea_pct):
    """Moles flue gas per mol fuel (complete combustion) + HHV kJ/mol."""
    o2_req = sum(x * (FUEL[s][0] + FUEL[s][1] / 4)
                 for s, x in fuel.items() if s not in ("N2", "CO2", "O2"))
    co2 = sum(x * FUEL[s][0] for s, x in fuel.items()
              if s not in ("N2", "O2")) + fuel.get("CO2", 0.0)
    h2o = sum(x * FUEL[s][1] / 2 for s, x in fuel.items()
              if s not in ("N2", "CO2", "O2"))
    hhv = sum(x * FUEL[s][2] for s, x in fuel.items())

    o2_in = o2_req * (1 + ea_pct / 100)
    n2 = o2_in * AIR_RATIO + fuel.get("N2", 0.0)
    o2_out = o2_in - o2_req
    dry = {"CO2": co2, "N2": n2, "O2": o2_out}
    wet = dict(dry, H2O=h2o)
    return dry, wet, hhv


def compute_losses(fuel, excess_air, t_stack, t_air, radiation_pct, co_params):
    """Heat losses (%) and efficiency (%) at one excess-air value."""
    ea = float(excess_air)
    dry, wet, hhv = flue_gas(fuel, ea)
    if hhv <= 0:
        raise ValueError("Fuel has no heating value")

    dT = max(float(t_stack) - float(t_air), 0.0)
    Tm = 0.5 * ((float(t_stack) + 273.15) + (float(t_air) + 273.15))

    stack_loss = 100 * sum(m * _cp(s, Tm) for s, m in wet.items()) * dT / hhv
    moisture_loss = 100 * wet["H2O"] * H_VAP / hhv

    p = {"co_max_pct": 0.30, "co_tau": 4.0}    # assumed exponential curve, Exponential shape: CO rises sharply as excess air falls (see US patent 6,712,604). 
    if co_params:                              # the constants 0.30 and 4.0 are our own assumptions, not values from that source.
        p.update(co_params)
    co_pct_dry = p["co_max_pct"] * math.exp(-max(ea, 0.0) / p["co_tau"])

    dry_tot = sum(dry.values())
    co_mol = dry_tot * co_pct_dry / (100 - co_pct_dry) if co_pct_dry > 0 else 0.0
    co_loss = 100 * co_mol * CO_TO_CO2 / hhv

    rad = float(radiation_pct or 0.0)
    total = stack_loss + moisture_loss + co_loss + rad
    dry_tot2 = dry_tot + co_mol

    return {
        "o2_dry": 100 * dry["O2"] / dry_tot2,
        "co2_dry": 100 * dry["CO2"] / dry_tot2,
        "co_dry": 100 * co_mol / dry_tot2,
        "n2_dry": 100 * dry["N2"] / dry_tot2,
        "stack_loss": stack_loss,
        "moisture_loss": moisture_loss,
        "co_loss": co_loss,
        "radiation_loss": rad,
        "total_loss": total,
        "efficiency": 100 - total,
    }


if __name__ == "__main__":
    fuel = {"CH4": 0.90, "C2H6": 0.05, "C3H8": 0.02, "N2": 0.02, "CO2": 0.01}
    for ea in (0, 10, 20, 50):
        r = compute_losses(fuel, ea, 200.0, 25.0, 2.0, None)
        print(ea, {k: round(v, 3) for k, v in r.items()})
