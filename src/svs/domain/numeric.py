"""Small numeric validation helpers shared by domain components."""

import math
from numbers import Real


def finite_float(value: object) -> float | None:
    """Return ``value`` as a finite float, or None if it is not one.

    None is returned for non-numbers, booleans, NaN, infinities, and integers
    too large to represent as a float (which would otherwise raise
    ``OverflowError``).
    """
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    return number if math.isfinite(number) else None


def short_repr(value: object, limit: int = 60) -> str:
    """``repr(value)``, shortened so oversized values do not flood messages."""
    text = repr(value)
    return text if len(text) <= limit else text[: limit - 3] + "..."
