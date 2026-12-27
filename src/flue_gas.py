"""CHE-226 | Wet and dry flue gas composition.
"""

from math import isfinite
from numbers import Real
import numpy as np


# ============================================================
# FUNCTION 1: INPUT VALIDATION
# ============================================================

def check_products(products):
    """Use mol on one common fuel basis.
    Each gas is a number or a 1D NumPy array.
    """

    # Define required and permitted gas components

    required = {"CO2", "H2O", "N2", "O2", "CO"}

    allowed = required | {"CH4", "C2H6", "C3H8"}

    # Check input data type

    if not isinstance(products, dict):
        raise TypeError("Supply a dictionary of outlet moles.")

    # Identify missing and unexpected gases

    missing = required - set(products)

    extra = set(products) - allowed

    if missing:
        raise ValueError(
            f"Missing gases {missing}. Enter 0 for an absent gas."
        )

    if extra:
        raise ValueError(f"Unexpected fields {extra}.")

    moles = {}
    size = None

    # Validate individual gas quantities

    for gas, value in products.items():

        # Check single numerical values

        if isinstance(value, Real) and not isinstance(value, bool):

            x = float(value)

            valid = isfinite(x) and x >= 0

        # Check NumPy arrays for multiple operating conditions

        elif isinstance(value, np.ndarray) and value.dtype.kind in "iuf":

            if value.ndim != 1 or value.size == 0:
                raise ValueError(
                    f"{gas} needs a nonempty 1D array."
                )

            if size is not None and value.size != size:
                raise ValueError(
                    "Gas arrays must have equal lengths."
                )

            size = value.size

            x = value.astype(float)

            valid = np.isfinite(x).all() and (x >= 0).all()

        else:
            raise TypeError(
                f"{gas} needs a number or numeric NumPy array."
            )

        if not valid:
            raise ValueError(
                f"{gas} moles must be finite and non-negative."
            )

        moles[gas] = x

    # Repeat fixed quantities for multiple operating conditions

    if size is not None:

        for gas, x in moles.items():

            if np.isscalar(x):
                moles[gas] = np.full(size, x)

    return moles


# ============================================================
# FUNCTION 2: FLUE GAS COMPOSITION
# ============================================================

def calculate_flue_gas(products):
    """Calculate mole percentages from balanced outlet amounts,
    including carbon monoxide.
    """

    # Validate input

    n = check_products(products)

    # Remove water vapour for dry basis calculation

    dry = {
        gas: x
        for gas, x in n.items()
        if gas != "H2O"
    }

    # Calculate total dry and wet moles

    total_dry = sum(dry.values())

    total_wet = total_dry + n["H2O"]

    # Prevent division by zero

    if np.any(total_dry <= 0):
        raise ValueError(
            "Every case needs at least one dry gas."
        )

    # Check for numerical overflow

    if not np.all(np.isfinite(total_wet)):
        raise ValueError(
            "Total moles overflowed. Use a smaller fuel basis."
        )

    # Calculate water-to-dry-gas molar ratio

    water_to_dry = n["H2O"] / total_dry

    if not np.all(np.isfinite(water_to_dry)):
        raise ValueError(
            "Water-to-dry ratio overflowed. Check the input units."
        )

    # Calculate wet mole percentages

    wet_pct = {
        gas: x / total_wet * 100
        for gas, x in n.items()
    }

    # Calculate dry mole percentages

    dry_pct = {
        gas: x / total_dry * 100
        for gas, x in dry.items()
    }

    # Return all calculated engineering quantities

    return {
        "moles": n,
        "total_wet": total_wet,
        "total_dry": total_dry,
        "wet_pct": wet_pct,
        "dry_pct": dry_pct,
        "water_to_dry": water_to_dry,
        "co_ppm_dry": n["CO"] / total_dry * 1_000_000,
    }


# ============================================================
# FUNCTION 3: FORMATTED RESULT TABLE
# ============================================================

def print_composition(result, case=0):
    """Print a single operating condition.
    Round only for display.
    """

    def at(value):
        return np.atleast_1d(value)[case]

    # Display table headings

    print(f"{'Gas':<8}{'mol':>12}{'Wet mol %':>14}{'Dry mol %':>14}")

    # Display individual gas compositions

    for gas, amount in result["moles"].items():

        wet = at(result["wet_pct"][gas])

        dry = "-"

        if gas != "H2O":
            dry = f"{at(result['dry_pct'][gas]):.4f}"

        print(f"{gas:<8}{at(amount):>12.5g}{wet:>14.4f}{dry:>14}")

    # Display additional engineering results

    print(f"Wet total = {at(result['total_wet']):.5g} mol")

    print(f"Dry total = {at(result['total_dry']):.5g} mol")

    print(f"Dry CO = {at(result['co_ppm_dry']):.3f} ppm")


# ============================================================
# SAMPLE CALCULATION
# ============================================================

if __name__ == "__main__":

    # Complete combustion of methane
    # CH4 + 2O2 -> CO2 + 2H2O
    #
    # Fuel supplied = 1 mol CH4
    # Air supplied = 10 mol
    # Air composition = 21% O2 and 79% N2
    # Excess air = 5%

    products = {
        "CO2": 1,
        "H2O": 2,
        "N2": 7.9,
        "O2": 0.1,
        "CO": 0
    }

    # Perform calculations

    result = calculate_flue_gas(products)

    # Display results

    print_composition(result)

# Generate excess air values from 0% to 50%

excess_air = np.arange(0, 51)

# Example for complete combustion of methane

extra_o2 = 2 * excess_air / 100

nitrogen = (2 + extra_o2) * 79 / 21

products = {
    "CO2": 1,
    "H2O": 2,
    "N2": nitrogen,
    "O2": extra_o2,
    "CO": 0
}

# Calculate all 51 conditions simultaneously

results = calculate_flue_gas(products)

# Display results at 20% excess air

print_composition(results, case=20)
