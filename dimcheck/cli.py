"""Command line front end for the dimension checker.

    dimcheck "F = m*a" --symbol F=N m=kg a=m/s2
    dimcheck --convert 1 km --to m
    dimcheck --list-units
    dimcheck --cases cases.json --json
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Dict, List

from .core import (
    UNITS,
    DimensionError,
    Quantity,
    check_equation,
    get_unit,
    symbols_from_units,
)


def _parse_symbol_args(items: List[str]) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise SystemExit(f"symbol must look like name=unit, got {item!r}")
        name, unit_name = item.split("=", 1)
        mapping[name.strip()] = unit_name.strip()
    return mapping


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="dimcheck",
        description="Check physics and engineering formulas by SI base dimensions.",
    )
    ap.add_argument("equation", nargs="?", help="formula to check, e.g. 'F = m*a'")
    ap.add_argument("--symbol", nargs="*", default=[], metavar="NAME=UNIT",
                    help="what each symbol stands for, e.g. F=N m=kg a=m/s2")
    ap.add_argument("--convert", nargs=2, metavar=("VALUE", "UNIT"),
                    help="convert a value from one unit to another, with --to")
    ap.add_argument("--to", help="target unit for --convert")
    ap.add_argument("--cases", help="JSON file of {'equation': ..., 'symbols': {...}} cases")
    ap.add_argument("--list-units", action="store_true", help="print the unit table")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    if args.list_units:
        rows = [
            {"unit": u.name, "factor": u.factor, "dimension": u.dimension.format()}
            for u in sorted(UNITS.values(), key=lambda x: x.name)
        ]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for row in rows:
                print(f"{row['unit']:>8}  {row['factor']:<12g} {row['dimension']}")
        return 0

    if args.convert:
        value_text, from_unit = args.convert
        if not args.to:
            raise SystemExit("--convert needs --to TARGET")
        try:
            q = Quantity(float(value_text), get_unit(from_unit)).to(args.to)
        except (DimensionError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps({"value": q.value, "unit": q.unit.name}))
        else:
            print(f"{value_text} {from_unit} = {q.value:g} {q.unit.name}")
        return 0

    if args.cases:
        try:
            cases = json.load(open(args.cases, encoding="utf-8"))
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        results = []
        for case in cases:
            symbols = symbols_from_units(case.get("symbols", {}))
            results.append(check_equation(case["equation"], symbols).as_dict())
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            for r in results:
                mark = "ok  " if r["ok"] else "FAIL"
                print(f"{mark} {r['lhs']} = {r['rhs']}   "
                      f"[{r['lhs_name']} vs {r['rhs_name']}] {r['error']}".rstrip())
        return 0 if all(r["ok"] for r in results) else 1

    if not args.equation:
        ap.print_help()
        return 2

    try:
        symbols = symbols_from_units(_parse_symbol_args(args.symbol))
    except DimensionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = check_equation(args.equation, symbols)
    if args.json:
        print(json.dumps(result.as_dict(), indent=2))
    else:
        status = "consistent" if result.ok else "MISMATCH"
        print(f"{result.lhs} = {result.rhs}: {status}")
        print(f"  left : {result.lhs_dimension.format()}  ({result.lhs_name})")
        print(f"  right: {result.rhs_dimension.format()}  ({result.rhs_name})")
        if result.error:
            print(f"  reason: {result.error}")
    return 0 if result.ok else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
