"""Tests for the Amer Karim Dimension Checker.

The reference cases in tools/reference_cases.json are checked here as well, so
the engine and the published reference cannot drift apart.
"""

from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import pytest

from dimcheck import (
    BASE,
    DIMENSIONLESS,
    UNITS,
    DimensionError,
    Quantity,
    check,
    check_equation,
    dim,
    dimension_name,
    get_unit,
    parse,
    symbols_from_units,
)
from dimcheck.core import parse_unit

FORCE = dim(1, 1, -2, 0, 0, 0, 0)
ENERGY = dim(1, 2, -2, 0, 0, 0, 0)
POWER = dim(1, 2, -3, 0, 0, 0, 0)
PRESSURE = dim(1, -1, -2, 0, 0, 0, 0)
VELOCITY = dim(0, 1, -1, 0, 0, 0, 0)
ACCELERATION = dim(0, 1, -2, 0, 0, 0, 0)


def test_seven_base_quantities():
    assert len(BASE) == 7
    assert UNITS["N"].dimension == FORCE
    assert UNITS["J"].dimension == ENERGY
    assert UNITS["W"].dimension == POWER
    assert UNITS["Pa"].dimension == PRESSURE
    assert UNITS["m/s"].dimension == VELOCITY
    assert UNITS["m/s2"].dimension == ACCELERATION


def test_derived_units_are_consistent_with_their_definitions():
    # Each of these must hold from the definition of the unit, not from a table
    # entry that happens to agree.
    assert UNITS["N"].dimension == UNITS["kg"].dimension * UNITS["m/s2"].dimension
    assert UNITS["J"].dimension == UNITS["N"].dimension * UNITS["m"].dimension
    assert UNITS["W"].dimension == UNITS["J"].dimension / UNITS["s"].dimension
    assert UNITS["Pa"].dimension == UNITS["N"].dimension / (UNITS["m"].dimension ** 2)
    assert UNITS["V"].dimension == UNITS["W"].dimension / UNITS["A"].dimension
    assert UNITS["ohm"].dimension == UNITS["V"].dimension / UNITS["A"].dimension
    assert UNITS["C"].dimension == UNITS["A"].dimension * UNITS["s"].dimension
    assert UNITS["F"].dimension == UNITS["C"].dimension / UNITS["V"].dimension
    assert UNITS["T"].dimension == UNITS["Wb"].dimension / (UNITS["m"].dimension ** 2)
    assert UNITS["H"].dimension == UNITS["Wb"].dimension / UNITS["A"].dimension


def test_arithmetic_on_dimensions():
    assert FORCE * UNITS["m"].dimension == ENERGY
    assert ENERGY / UNITS["s"].dimension == POWER
    assert (VELOCITY ** 2) == dim(0, 2, -2, 0, 0, 0, 0)
    assert (dim(0, 2, 0, 0, 0, 0, 0) ** Fraction(1, 2)) == dim(0, 1, 0, 0, 0, 0, 0)
    assert FORCE / FORCE == DIMENSIONLESS


def test_names():
    assert dimension_name(FORCE) == "force"
    assert dimension_name(VELOCITY) == "velocity"
    assert dimension_name(DIMENSIONLESS) == "dimensionless"
    assert dimension_name(dim(0, 0, -1, 0, 0, 0, 1)) == "s^-1 cd"


def test_parse_basics():
    env = symbols_from_units({"m": "kg", "a": "m/s2"})
    assert parse("m*a", env) == FORCE
    assert parse("(m*a)", env) == FORCE
    assert parse("m*a/2", env) == FORCE       # a number carries no dimension
    assert parse("2*m*a", env) == FORCE


def test_exponent_precedence():
    # t^2/2 means (t^2)/2, not t^(2/2). A fractional exponent needs parentheses.
    env = symbols_from_units({"t": "s"})
    assert parse("t^2/2", env) == dim(0, 0, 2, 0, 0, 0, 0)
    assert parse("t^(1/2)", env) == dim(0, 0, Fraction(1, 2), 0, 0, 0, 0)
    assert parse("t^-2", env) == dim(0, 0, -2, 0, 0, 0, 0)


def test_addition_requires_equal_dimensions():
    env = symbols_from_units({"x": "m", "v": "m/s", "a": "m/s2", "t": "s"})
    assert parse("v*t + a*t^2/2", env) == dim(0, 1, 0, 0, 0, 0, 0)
    with pytest.raises(DimensionError):
        parse("v*t + a*t", env)


def test_unknown_symbol_and_bad_syntax():
    env = symbols_from_units({"m": "kg"})
    with pytest.raises(DimensionError):
        parse("m*q", env)
    with pytest.raises(DimensionError):
        parse("m*", env)
    with pytest.raises(DimensionError):
        parse("(m", env)
    with pytest.raises(DimensionError):
        parse("m $ 2", env)


def test_constants_are_dimensionless():
    env = symbols_from_units({"T": "s", "L": "m", "g": "m/s2"})
    assert parse("2*pi*(L/g)^(1/2)", env) == dim(0, 0, 1, 0, 0, 0, 0)


def test_equations():
    env = symbols_from_units({"F": "N", "m": "kg", "a": "m/s2", "E": "J", "v": "m/s"})
    assert check("F", "m*a", env)
    assert not check("E", "m*v", env)
    ok = check_equation("F = m*a", env)
    assert ok.ok and ok.lhs_name == "force" and ok.rhs_name == "force"
    bad = check_equation("E = m*v", env)
    assert not bad.ok and bad.lhs_name == "energy" and bad.rhs_name == "momentum"
    broken = check_equation("F = m*", env)
    assert not broken.ok and broken.error


def test_unit_conversions():
    assert Quantity(1.0, get_unit("km")).to("m").value == pytest.approx(1000.0)
    assert Quantity(60.0, get_unit("min")).to("s").value == pytest.approx(3600.0)
    assert Quantity(1.0, get_unit("bar")).to("Pa").value == pytest.approx(100000.0)
    assert Quantity(1.0, get_unit("kWh")).to("J").value == pytest.approx(3.6e6)
    assert Quantity(1.0, get_unit("L")).to("cm^3").value == pytest.approx(1000.0)
    with pytest.raises(DimensionError):
        Quantity(1.0, get_unit("m")).to("s")


def test_unit_expressions():
    assert parse_unit("m^2").dimension == dim(0, 2, 0, 0, 0, 0, 0)
    assert parse_unit("m^3").dimension == dim(0, 3, 0, 0, 0, 0, 0)
    assert parse_unit("N/m").dimension == dim(1, 0, -2, 0, 0, 0, 0)
    assert parse_unit("kg/m3").dimension == dim(1, -3, 0, 0, 0, 0, 0)
    assert parse_unit("km/h").factor == pytest.approx(1000.0 / 3600.0)
    assert parse_unit("km/h").dimension == VELOCITY
    with pytest.raises(DimensionError):
        parse_unit("furlong")


def test_legacy_interface():
    # The first version of this repository exported DIM, UNITS, parse and check
    # over (M, L, T) triples; both spellings must keep working.
    env = {"F": UNITS["N"].dimension, "m": UNITS["kg"].dimension,
           "a": UNITS["m/s2"].dimension}
    assert check("F", "m*a", env)
    env3 = {"a": (1, 2, -2), "b": (1, 2, -2)}
    assert parse("a*b/b", env3) == dim(1, 2, -2, 0, 0, 0, 0)


def test_reference_cases_match_the_published_table():
    path = Path(__file__).resolve().parent.parent / "tools" / "reference_cases.json"
    cases = json.loads(path.read_text(encoding="utf-8"))
    assert len(cases) >= 15
    for case in cases:
        symbols = symbols_from_units(case["symbols"])
        result = check_equation(case["equation"], symbols)
        expected = case["expect"] == "ok"
        assert result.ok == expected, f"{case['equation']}: {result.as_dict()}"
