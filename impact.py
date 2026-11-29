"""Estimated transportation carbon emission savings."""

EMISSION_FACTORS = {
    "Car": 0.192,
    "Motorcycle": 0.103,
    "Bus": 0.080,
    "Train": 0.041,
    "Cycling": 0.0,
    "Walking": 0.0
}


def calculate_savings(distance, current_mode,
                      alternative_mode, days=22):
    """Estimate monthly operational CO2e savings."""

    if distance < 0 or days < 0:
        raise ValueError("Values cannot be negative.")

    if current_mode not in EMISSION_FACTORS:
        raise ValueError("Invalid transport mode.")

    if alternative_mode not in EMISSION_FACTORS:
        raise ValueError("Invalid alternative mode.")

    current = EMISSION_FACTORS[current_mode]
    alternative = EMISSION_FACTORS[alternative_mode]

    return round(
        distance * days * (current - alternative), 2
    )