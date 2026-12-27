AIR_RATIO = 3.76

fuel = {
    "CH4": 0.90,
    "C2H6": 0.05,
    "C3H8": 0.02,
    "N2": 0.02,
    "CO2": 0.01
}


def validate_fuel(fuel):

    required = ["CH4", "C2H6", "C3H8", "N2", "CO2"]

    if any(component not in fuel for component in required):
        raise ValueError("Incomplete fuel composition")

    if any(fuel[component] < 0 for component in required):
        raise ValueError("Fuel fractions cannot be negative")

    if abs(sum(fuel.values()) - 1.0) > 1e-6:
        raise ValueError("Fuel fractions must sum to 1")

    return True


def theoretical_oxygen(fuel):

    validate_fuel(fuel)

    O2_required = (
        2 * fuel["CH4"]
        + 3.5 * fuel["C2H6"]
        + 5 * fuel["C3H8"]
    )

    return O2_required


def theoretical_air(fuel):

    O2_required = theoretical_oxygen(fuel)

    air_required = O2_required * (1 + AIR_RATIO)

    return air_required


def combustion_products(fuel, excess_air, co_carbon_fraction=0.0):

    validate_fuel(fuel)

    if not 0 <= excess_air <= 100:
        raise ValueError("Excess air must be between 0 and 100")

    if not 0 <= co_carbon_fraction < 1:
        raise ValueError("Invalid CO carbon fraction")

    O2_st = theoretical_oxygen(fuel)

    carbon = (
        fuel["CH4"]
        + 2 * fuel["C2H6"]
        + 3 * fuel["C3H8"]
    )

    H2O = (
        2 * fuel["CH4"]
        + 3 * fuel["C2H6"]
        + 4 * fuel["C3H8"]
    )

    CO = carbon * co_carbon_fraction

    CO2 = fuel["CO2"] + carbon - CO

    O2_in = O2_st * (1 + excess_air / 100)

    O2_consumed = O2_st - 0.5 * CO

    O2_out = O2_in - O2_consumed

    N2 = O2_in * AIR_RATIO + fuel["N2"]

    return {
        "CO2": CO2,
        "H2O": H2O,
        "N2": N2,
        "O2": O2_out,
        "CO": CO
    }


def fuel_properties(fuel):

    validate_fuel(fuel)

    carbon = (
        fuel["CH4"]
        + 2 * fuel["C2H6"]
        + 3 * fuel["C3H8"]
    )

    water = (
        2 * fuel["CH4"]
        + 3 * fuel["C2H6"]
        + 4 * fuel["C3H8"]
    )

    LHV = (
        802.3 * fuel["CH4"]
        + 1428.0 * fuel["C2H6"]
        + 2043.0 * fuel["C3H8"]
    )

    return {
        "Carbon": carbon,
        "Water": water,
        "LHV": LHV
    }
print("FUEL VALIDATION:", validate_fuel(fuel))

print("THEORETICAL OXYGEN:",
      theoretical_oxygen(fuel))

print("THEORETICAL AIR:",
      theoretical_air(fuel))

print("COMBUSTION PRODUCTS:",
      combustion_products(fuel, 20))

print("FUEL PROPERTIES:",
      fuel_properties(fuel))
