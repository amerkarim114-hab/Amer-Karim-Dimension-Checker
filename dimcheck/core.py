"""Dimensional analysis in SI base dimensions.

A dimension is a vector of exponents over the seven SI base quantities. A unit
carries a conversion factor to base SI plus a dimension. Expressions are parsed
with a small recursive-descent parser so that a formula can be checked without
evaluating it numerically.

The reference answers this module produces are what the Dimensio web tool has to
agree with, which is why the tests pin exact dimension vectors rather than
strings.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, Mapping, Sequence, Tuple, Union

# The seven SI base quantities, in a fixed order. Every dimension vector in this
# module has seven entries in this order.
BASE: Tuple[str, ...] = ("kg", "m", "s", "A", "K", "mol", "cd")

Exponent = Union[int, Fraction]

# Mathematical constants that carry no dimension, so a formula may use them
# without listing them among the symbols.
DIMENSIONLESS_CONSTANTS = frozenset({"pi", "e"})


class DimensionError(ValueError):
    """Raised when an expression is not dimensionally valid."""


def _norm(exponents: Iterable[Exponent]) -> Tuple[Fraction, ...]:
    return tuple(Fraction(x) for x in exponents)


@dataclass(frozen=True)
class Dim:
    """A dimension: exponents over the SI base quantities."""

    exponents: Tuple[Fraction, ...]

    def __post_init__(self) -> None:
        if len(self.exponents) != len(BASE):
            raise DimensionError(
                f"a dimension needs {len(BASE)} exponents, got {len(self.exponents)}"
            )

    # -- arithmetic ---------------------------------------------------------
    def __mul__(self, other: "Dim") -> "Dim":
        return Dim(tuple(a + b for a, b in zip(self.exponents, other.exponents)))

    def __truediv__(self, other: "Dim") -> "Dim":
        return Dim(tuple(a - b for a, b in zip(self.exponents, other.exponents)))

    def __pow__(self, power: Exponent) -> "Dim":
        p = Fraction(power)
        return Dim(tuple(a * p for a in self.exponents))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Dim) and self.exponents == other.exponents

    def __hash__(self) -> int:
        return hash(self.exponents)

    # -- presentation -------------------------------------------------------
    def is_dimensionless(self) -> bool:
        return all(e == 0 for e in self.exponents)

    def as_dict(self) -> Dict[str, Fraction]:
        return {name: e for name, e in zip(BASE, self.exponents) if e != 0}

    def format(self) -> str:
        """Base-unit form, e.g. 'kg m s^-2'."""
        if self.is_dimensionless():
            return "1"
        parts = []
        for name, e in zip(BASE, self.exponents):
            if e == 0:
                continue
            if e == 1:
                parts.append(name)
            else:
                parts.append(f"{name}^{_fmt_exp(e)}")
        return " ".join(parts)


def _fmt_exp(e: Fraction) -> str:
    if e.denominator == 1:
        return str(e.numerator)
    return f"({e.numerator}/{e.denominator})"


def dim(*exponents: Exponent) -> Dim:
    """Build a Dim from seven exponents, in BASE order."""
    if len(exponents) == 1 and isinstance(exponents[0], (tuple, list)):
        exponents = tuple(exponents[0])  # type: ignore[assignment]
    return Dim(_norm(exponents))


DIMENSIONLESS = dim(0, 0, 0, 0, 0, 0, 0)


@dataclass(frozen=True)
class Unit:
    """A unit: a factor to base SI and a dimension."""

    name: str
    factor: float
    dimension: Dim

    def __str__(self) -> str:
        return self.name


def unit(name: str, factor: float, *exponents: Exponent) -> Unit:
    return Unit(name, factor, dim(*exponents))


# -- unit table -------------------------------------------------------------
# Base units
_BASE_UNITS = {
    "kg": unit("kg", 1.0, 1, 0, 0, 0, 0, 0, 0),
    "m": unit("m", 1.0, 0, 1, 0, 0, 0, 0, 0),
    "s": unit("s", 1.0, 0, 0, 1, 0, 0, 0, 0),
    "A": unit("A", 1.0, 0, 0, 0, 1, 0, 0, 0),
    "K": unit("K", 1.0, 0, 0, 0, 0, 1, 0, 0),
    "mol": unit("mol", 1.0, 0, 0, 0, 0, 0, 1, 0),
    "cd": unit("cd", 1.0, 0, 0, 0, 0, 0, 0, 1),
}

# Derived units with their exact dimension, written out rather than derived from
# formulas, so a typo in a formula cannot quietly change the table.
_DERIVED_UNITS = {
    "N": unit("N", 1.0, 1, 1, -2, 0, 0, 0, 0),
    "J": unit("J", 1.0, 1, 2, -2, 0, 0, 0, 0),
    "W": unit("W", 1.0, 1, 2, -3, 0, 0, 0, 0),
    "Pa": unit("Pa", 1.0, 1, -1, -2, 0, 0, 0, 0),
    "Hz": unit("Hz", 1.0, 0, 0, -1, 0, 0, 0, 0),
    "C": unit("C", 1.0, 0, 0, 1, 1, 0, 0, 0),
    "V": unit("V", 1.0, 1, 2, -3, -1, 0, 0, 0),
    "ohm": unit("ohm", 1.0, 1, 2, -3, -2, 0, 0, 0),
    "F": unit("F", 1.0, -1, -2, 4, 2, 0, 0, 0),
    "Wb": unit("Wb", 1.0, 1, 2, -2, -1, 0, 0, 0),
    "T": unit("T", 1.0, 1, 0, -2, -1, 0, 0, 0),
    "H": unit("H", 1.0, 1, 2, -2, -2, 0, 0, 0),
    "S": unit("S", 1.0, -1, -2, 3, 2, 0, 0, 0),
    "rad": unit("rad", 1.0, 0, 0, 0, 0, 0, 0, 0),
    "sr": unit("sr", 1.0, 0, 0, 0, 0, 0, 0, 0),
    "kat": unit("kat", 1.0, 0, 0, -1, 0, 0, 1, 0),
}

# Non-SI units that appear in school physics and engineering, with their exact
# conversion to base SI.
_OTHER_UNITS = {
    "g": unit("g", 1e-3, 1, 0, 0, 0, 0, 0, 0),
    "cm": unit("cm", 1e-2, 0, 1, 0, 0, 0, 0, 0),
    "mm": unit("mm", 1e-3, 0, 1, 0, 0, 0, 0, 0),
    "km": unit("km", 1e3, 0, 1, 0, 0, 0, 0, 0),
    "ms": unit("ms", 1e-3, 0, 0, 1, 0, 0, 0, 0),
    "min": unit("min", 60.0, 0, 0, 1, 0, 0, 0, 0),
    "h": unit("h", 3600.0, 0, 0, 1, 0, 0, 0, 0),
    "day": unit("day", 86400.0, 0, 0, 1, 0, 0, 0, 0),
    "L": unit("L", 1e-3, 0, 3, 0, 0, 0, 0, 0),
    "mL": unit("mL", 1e-6, 0, 3, 0, 0, 0, 0, 0),
    "t": unit("t", 1e3, 1, 0, 0, 0, 0, 0, 0),
    "bar": unit("bar", 1e5, 1, -1, -2, 0, 0, 0, 0),
    "atm": unit("atm", 101325.0, 1, -1, -2, 0, 0, 0, 0),
    "kWh": unit("kWh", 3.6e6, 1, 2, -2, 0, 0, 0, 0),
    "rpm": unit("rpm", 2 * 3.141592653589793 / 60.0, 0, 0, -1, 0, 0, 0, 0),
    "1": unit("1", 1.0, 0, 0, 0, 0, 0, 0, 0),
    # Spellings that show up in school formulas, kept so "m/s2" works as typed.
    "m/s": unit("m/s", 1.0, 0, 1, -1, 0, 0, 0, 0),
    "m/s2": unit("m/s2", 1.0, 0, 1, -2, 0, 0, 0, 0),
    "m/s^2": unit("m/s^2", 1.0, 0, 1, -2, 0, 0, 0, 0),
    "kg/m3": unit("kg/m3", 1.0, 1, -3, 0, 0, 0, 0, 0),
}

UNITS: Dict[str, Unit] = {**_BASE_UNITS, **_DERIVED_UNITS, **_OTHER_UNITS}

# Names for the dimensions that come up in school physics, for readable output.
NAMED_DIMENSIONS: Dict[Dim, str] = {
    u.dimension: name
    for name, u in [
        ("force", UNITS["N"]),
        ("energy", UNITS["J"]),
        ("power", UNITS["W"]),
        ("pressure", UNITS["Pa"]),
        ("frequency", UNITS["Hz"]),
        ("charge", UNITS["C"]),
        ("voltage", UNITS["V"]),
        ("resistance", UNITS["ohm"]),
        ("capacitance", UNITS["F"]),
        ("magnetic flux", UNITS["Wb"]),
        ("magnetic flux density", UNITS["T"]),
        ("inductance", UNITS["H"]),
        ("conductance", UNITS["S"]),
    ]
}
NAMED_DIMENSIONS[DIMENSIONLESS] = "dimensionless"
NAMED_DIMENSIONS[dim(0, 1, -1, 0, 0, 0, 0)] = "velocity"
NAMED_DIMENSIONS[dim(0, 1, -2, 0, 0, 0, 0)] = "acceleration"
NAMED_DIMENSIONS[dim(1, 0, 0, 0, 0, 0, 0)] = "mass"
NAMED_DIMENSIONS[dim(0, 1, 0, 0, 0, 0, 0)] = "length"
NAMED_DIMENSIONS[dim(0, 0, 1, 0, 0, 0, 0)] = "time"
NAMED_DIMENSIONS[dim(1, -3, 0, 0, 0, 0, 0)] = "density"
NAMED_DIMENSIONS[dim(1, 1, -1, 0, 0, 0, 0)] = "momentum"
NAMED_DIMENSIONS[dim(0, 2, 0, 0, 0, 0, 0)] = "area"
NAMED_DIMENSIONS[dim(0, 3, 0, 0, 0, 0, 0)] = "volume"
NAMED_DIMENSIONS[dim(1, 2, -3, -1, 0, 0, 0)] = "voltage"


def dimension_name(d: Dim) -> str:
    """A readable name for a dimension: 'force', 'velocity', or the base form."""
    return NAMED_DIMENSIONS.get(d, d.format())


# -- quantity ---------------------------------------------------------------
@dataclass(frozen=True)
class Quantity:
    """A number with a unit, convertible to base SI."""

    value: float
    unit: Unit

    @property
    def dimension(self) -> Dim:
        return self.unit.dimension

    def to_base(self) -> float:
        return self.value * self.unit.factor

    def to(self, target: Union[Unit, str]) -> "Quantity":
        if isinstance(target, str):
            target = parse_unit(target)
        if target.dimension != self.unit.dimension:
            raise DimensionError(
                f"cannot convert {self.unit.name} ({dimension_name(self.unit.dimension)}) "
                f"to {target.name} ({dimension_name(target.dimension)})"
            )
        return Quantity(self.to_base() / target.factor, target)


def get_unit(name: str) -> Unit:
    try:
        return UNITS[name]
    except KeyError:
        raise DimensionError(f"unknown unit {name!r}") from None


# -- expression parser ------------------------------------------------------
Token = Tuple[str, str]


def tokenize(expr: str) -> list:
    tokens: list = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit() or (ch == "." and i + 1 < n and expr[i + 1].isdigit()):
            j = i
            while j < n and (expr[j].isdigit() or expr[j] == "."):
                j += 1
            tokens.append(("num", expr[i:j]))
            i = j
        elif ch.isalpha() or ch == "_":
            j = i
            while j < n and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            tokens.append(("name", expr[i:j]))
            i = j
        elif ch in "+-*/^()":
            tokens.append((ch, ch))
            i += 1
        else:
            raise DimensionError(f"unexpected character {ch!r} in {expr!r}")
    return tokens


class _Parser:
    """Recursive descent over dimension expressions.

    expr    := term (('+' | '-') term)*
    term    := power (('*' | '/') power)*
    power   := unary ('^' exponent)?
    unary   := ('-' | '+')? atom
    atom    := number | name | '(' expr ')'
    """

    def __init__(self, tokens: Sequence[Token], symbols: Mapping[str, Dim]):
        self.tokens = list(tokens)
        self.pos = 0
        self.symbols = {k: _as_dim(v) for k, v in symbols.items()}

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def eat(self, kind=None):
        tok = self.peek()
        if tok[0] is None:
            raise DimensionError("unexpected end of expression")
        if kind is not None and tok[0] != kind:
            raise DimensionError(f"expected {kind}, got {tok[1]!r}")
        self.pos += 1
        return tok

    def parse(self) -> Dim:
        value = self.expr()
        if self.pos != len(self.tokens):
            raise DimensionError(f"unexpected {self.peek()[1]!r} at the end")
        return value

    def expr(self) -> Dim:
        value = self.term()
        while self.peek()[0] in ("+", "-"):
            self.eat()
            other = self.term()
            if other != value:
                raise DimensionError(
                    "cannot add or subtract "
                    f"{dimension_name(value)} and {dimension_name(other)}"
                )
        return value

    def term(self) -> Dim:
        value = self.power()
        while self.peek()[0] in ("*", "/"):
            op = self.eat()[0]
            other = self.power()
            value = value * other if op == "*" else value / other
        return value

    def power(self) -> Dim:
        base = self.unary()
        if self.peek()[0] == "^":
            self.eat("^")
            exponent = self.exponent()
            return base**exponent
        return base

    def exponent(self) -> Fraction:
        sign = 1
        if self.peek()[0] in ("+", "-"):
            if self.eat()[0] == "-":
                sign = -1
        if self.peek()[0] == "(":
            self.eat("(")
            num = Fraction(self.eat("num")[1])
            if self.peek()[0] == "/":
                self.eat("/")
                den = Fraction(self.eat("num")[1])
                num = num / den
            self.eat(")")
            return sign * num
        # A bare exponent is a single number: "t^2/2" means (t^2)/2, not t^(2/2).
        # Fractional exponents must be written in parentheses, as in "x^(1/2)".
        return sign * Fraction(self.eat("num")[1])

    def unary(self) -> Dim:
        if self.peek()[0] in ("+", "-"):
            self.eat()
        return self.atom()

    def atom(self) -> Dim:
        kind, text = self.peek()
        if kind == "num":
            self.eat()
            return DIMENSIONLESS
        if kind == "name":
            self.eat()
            if text not in self.symbols:
                if text in DIMENSIONLESS_CONSTANTS:
                    return DIMENSIONLESS
                raise DimensionError(f"unknown symbol {text!r}")
            return self.symbols[text]
        if kind == "(":
            self.eat("(")
            value = self.expr()
            self.eat(")")
            return value
        raise DimensionError(f"unexpected {text!r}")


def _as_dim(value) -> Dim:
    if isinstance(value, Dim):
        return value
    if isinstance(value, Unit):
        return value.dimension
    if isinstance(value, (tuple, list)):
        # Older callers passed (M, L, T) triples; pad the rest of the bases with 0.
        items = list(value)
        if len(items) < len(BASE):
            items = items + [0] * (len(BASE) - len(items))
        return Dim(_norm(items))
    raise DimensionError(f"cannot use {value!r} as a dimension")


def parse(expr: str, symbols: Mapping[str, object]) -> Dim:
    """Dimension of an expression, given a mapping of symbol names to Dim/Unit."""
    return _Parser(tokenize(expr), symbols).parse()


def check(lhs: str, rhs: str, symbols: Mapping[str, object]) -> bool:
    """True when both sides of the equation have the same dimension."""
    return parse(lhs, symbols) == parse(rhs, symbols)


@dataclass(frozen=True)
class CheckResult:
    """The outcome of checking one equation."""

    lhs: str
    rhs: str
    ok: bool
    lhs_dimension: Dim
    rhs_dimension: Dim
    error: str = ""

    @property
    def lhs_name(self) -> str:
        return dimension_name(self.lhs_dimension)

    @property
    def rhs_name(self) -> str:
        return dimension_name(self.rhs_dimension)

    def as_dict(self) -> dict:
        return {
            "lhs": self.lhs,
            "rhs": self.rhs,
            "ok": self.ok,
            "lhs_dimension": self.lhs_dimension.format(),
            "rhs_dimension": self.rhs_dimension.format(),
            "lhs_name": dimension_name(self.lhs_dimension),
            "rhs_name": dimension_name(self.rhs_dimension),
            "error": self.error,
        }


def check_equation(equation: str, symbols: Mapping[str, object]) -> CheckResult:
    """Check 'lhs = rhs', reporting the dimension of each side.

    A malformed or ill-typed expression comes back as a failed result with the
    reason in `error` instead of raising, so a table of formulas can be checked
    in one pass.
    """
    if "=" not in equation:
        raise DimensionError(f"{equation!r} has no '='")
    lhs, rhs = (part.strip() for part in equation.split("=", 1))
    try:
        d_lhs = parse(lhs, symbols)
    except DimensionError as exc:
        return CheckResult(lhs, rhs, False, DIMENSIONLESS, DIMENSIONLESS, str(exc))
    try:
        d_rhs = parse(rhs, symbols)
    except DimensionError as exc:
        return CheckResult(lhs, rhs, False, d_lhs, DIMENSIONLESS, str(exc))
    return CheckResult(lhs, rhs, d_lhs == d_rhs, d_lhs, d_rhs, "")


class _UnitParser:
    """Parses a unit expression such as 'm^2', 'N/m' or 'kg/m3'.

    Returns a Unit: the conversion factor multiplies and divides like the units
    do, so 'km/h' keeps the right factor to base SI.
    """

    def __init__(self, tokens: Sequence[Token]):
        self.tokens = list(tokens)
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def eat(self, kind=None):
        tok = self.peek()
        if tok[0] is None:
            raise DimensionError("unexpected end of unit expression")
        if kind is not None and tok[0] != kind:
            raise DimensionError(f"expected {kind}, got {tok[1]!r}")
        self.pos += 1
        return tok

    def parse(self) -> Unit:
        u = self.term()
        if self.pos != len(self.tokens):
            raise DimensionError(f"unexpected {self.peek()[1]!r} in a unit expression")
        return u

    def term(self) -> Unit:
        value = self.power()
        while self.peek()[0] in ("*", "/"):
            op = self.eat()[0]
            other = self.power()
            if op == "*":
                value = Unit(f"{value.name}*{other.name}", value.factor * other.factor,
                             value.dimension * other.dimension)
            else:
                value = Unit(f"{value.name}/{other.name}", value.factor / other.factor,
                             value.dimension / other.dimension)
        return value

    def power(self) -> Unit:
        base = self.atom()
        if self.peek()[0] == "^":
            self.eat("^")
            sign = 1
            if self.peek()[0] in ("+", "-"):
                if self.eat()[0] == "-":
                    sign = -1
            exp = Fraction(self.eat("num")[1]) * sign
            return Unit(f"{base.name}^{_fmt_exp(exp)}", base.factor ** float(exp),
                        base.dimension ** exp)
        return base

    def atom(self) -> Unit:
        kind, text = self.peek()
        if kind == "num":
            self.eat()
            return Unit(text, float(text), DIMENSIONLESS)
        if kind == "name":
            self.eat()
            if text not in UNITS:
                raise DimensionError(f"unknown unit {text!r}")
            return UNITS[text]
        if kind == "(":
            self.eat("(")
            value = self.term()
            self.eat(")")
            return value
        raise DimensionError(f"unexpected {text!r} in a unit expression")


def parse_unit(text: str) -> Unit:
    """Parse a unit expression: an exact name, or something like 'm^2' or 'N/m'."""
    if text in UNITS:
        return UNITS[text]
    return _UnitParser(tokenize(text)).parse()


def symbols_from_units(mapping: Mapping[str, str]) -> Dict[str, Dim]:
    """Turn {'F': 'N', 'm': 'kg'} into a symbol -> dimension mapping."""
    return {name: parse_unit(unit_name).dimension for name, unit_name in mapping.items()}
