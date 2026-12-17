<!-- ak-author -->
<p align="center">
  <a href="https://eng-amer-karim.vercel.app"><img src="author.png" width="88" height="88" alt="Eng. Amer Karim"></a><br>
  <a href="https://eng-amer-karim.vercel.app"><b>Eng. Amer Karim</b> — Senior 2027 · One Day or One Day</a>
</p>

---

# Amer Karim Dimension Checker

Checking physics and engineering formulas by their SI base dimensions, in Python: give a formula and what each symbol stands for, and the engine says whether the two sides have the same dimension, and what that dimension is.

[![CI](https://github.com/amerkarim114-hab/Amer-Karim-Dimension-Checker/actions/workflows/ci.yml/badge.svg)](https://github.com/amerkarim114-hab/Amer-Karim-Dimension-Checker/actions/workflows/ci.yml)

**Live demo:** https://amerkarim114-hab.github.io/Amer-Karim-Dimension-Checker/ - 19 formulas checked by the engine, with each side's dimension and the verdict.

This package is the **reference engine** for dimensional analysis in this account: the Dimensio web tool has to agree with the dimension vectors this module produces, which is why the tests pin exact vectors and why the published reference table lives in `tools/reference_cases.json`.

## What it does

A dimension is a vector of exponents over the seven SI base quantities: kg, m, s, A, K, mol, cd. A unit is that dimension plus a factor to base SI. The parser handles `+ - * / ^`, parentheses, decimal numbers, the constants `pi` and `e`, and fractional exponents written in parentheses (`x^(1/2)`).

```python
from dimcheck import check, check_equation, symbols_from_units

env = symbols_from_units({"F": "N", "m": "kg", "a": "m/s2"})
check("F", "m*a", env)                      # True

result = check_equation("E = m*v", symbols_from_units({"E": "J", "m": "kg", "v": "m/s"}))
result.ok          # False
result.lhs_name    # 'energy'
result.rhs_name    # 'momentum'
```

Exponent precedence follows the usual reading: `t^2/2` is `(t^2)/2`, so a fractional power needs parentheses, `(L/g)^(1/2)`.

## Command line

```bash
$ dimcheck "F = m*a" --symbol F=N m=kg a=m/s2
F = m*a: consistent
  left : kg m s^-2  (force)
  right: kg m s^-2  (force)

$ dimcheck "E = m*v" --symbol E=J m=kg v=m/s
E = m*v: MISMATCH
  left : kg m^2 s^-2  (energy)
  right: kg m s^-1  (momentum)

$ dimcheck --convert 1 km --to m
1 km = 1000 m

$ dimcheck --cases tools/reference_cases.json      # a whole table at once
$ dimcheck --list-units                            # the unit table
```

Add `--json` to any of these for machine-readable output. The exit code is 0 when everything checked out and 1 when something did not, so it can gate a build.

## Units and conversions

Base units (`kg`, `m`, `s`, `A`, `K`, `mol`, `cd`), the SI derived units (`N`, `J`, `W`, `Pa`, `Hz`, `C`, `V`, `ohm`, `F`, `Wb`, `T`, `H`, `S`, `kat`, `rad`, `sr`), and the units that show up in school physics (`g`, `cm`, `mm`, `km`, `ms`, `min`, `h`, `day`, `L`, `mL`, `t`, `bar`, `atm`, `kWh`, `rpm`).

Unit expressions are parsed too, so `m^2`, `m^3`, `N/m`, `kg/m3` and `km/h` all work as the unit of a symbol. `Quantity(1, get_unit("km")).to("m")` converts, and refuses a conversion between different dimensions.

## Tests

```bash
python -m pytest
```

14 tests, all passing, covering: the seven base quantities; every derived unit checked against its own definition (so a wrong table entry cannot hide); dimension arithmetic including fractional powers; named dimensions; parsing, precedence and the fractional-exponent rule; adding mismatched dimensions being an error; unknown symbols and broken syntax; `pi` as a constant; equations and their readable names; conversions including the refusals; unit expressions; the old `DIM`/`UNITS`/`parse`/`check` interface; and the published reference table checked case by case.

## CI

`.github/workflows/ci.yml` runs on Python 3.10, 3.11, 3.12 and 3.13: install, `pytest`, then the CLI itself - a consistent formula, a mismatched one that must be rejected, a conversion, and the whole reference table checked for 17 consistent and 2 rejected.

## Regenerating the demo data

```bash
python3 tools/gen_demo.py --index index.html
```

The script runs every case in `tools/reference_cases.json` through the engine, refuses to write the page if any verdict disagrees with the expected one, and writes both `demo_data.json` and the data block inside `index.html`.

## History

The first version of this repository was a single `dimcheck.py` with a three-axis (M, L, T) checker and a `test.py`. It has been replaced by the `dimcheck/` package with the full seven SI base dimensions, a unit table with conversion factors, a CLI and a pytest suite. The old import path still works: `from dimcheck import UNITS, parse, check` behaves as before, and short (M, L, T) tuples are padded to the seven bases.

## Licence

MIT. See [LICENSE](LICENSE).
