"""Amer Karim Dimension Checker - the reference engine for dimensional analysis.

The public names are the same ones the first version of this package exported
(`DIM`, `UNITS`, `parse`, `check`), so existing code keeps working; everything
else is additive.
"""

from .core import (
    BASE,
    DIMENSIONLESS,
    NAMED_DIMENSIONS,
    UNITS,
    CheckResult,
    Dim,
    DimensionError,
    Quantity,
    Unit,
    check,
    check_equation,
    dim,
    dimension_name,
    get_unit,
    parse,
    symbols_from_units,
    unit,
)

# Kept for callers that used the old three-axis name.
DIM = BASE

__all__ = [
    "BASE",
    "DIM",
    "DIMENSIONLESS",
    "NAMED_DIMENSIONS",
    "UNITS",
    "CheckResult",
    "Dim",
    "DimensionError",
    "Quantity",
    "Unit",
    "check",
    "check_equation",
    "dim",
    "dimension_name",
    "get_unit",
    "parse",
    "symbols_from_units",
    "unit",
]

__version__ = "1.0.0"
