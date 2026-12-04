"""Rounding for cent amounts. Integer math only."""


def round_half_up_div(numerator: int, denominator: int) -> int:
    """Integer division rounding halves up (for non-negative values)."""
    return (numerator * 2 + denominator) // (denominator * 2)
