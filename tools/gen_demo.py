#!/usr/bin/env python3
"""Regenerate demo_data.json and the data block of index.html.

Every row on the live page is produced by the engine itself: this script loads
tools/reference_cases.json, checks each formula with dimcheck.check_equation,
and writes the results into the page. Run from the repository root:

    python3 tools/gen_demo.py --index index.html
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dimcheck import UNITS, check_equation, symbols_from_units  # noqa: E402

CASE_FILE = Path(__file__).resolve().parent / "reference_cases.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="demo_data.json")
    ap.add_argument("--index", default=None)
    args = ap.parse_args()

    cases = json.loads(CASE_FILE.read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        symbols = symbols_from_units(case["symbols"])
        result = check_equation(case["equation"], symbols)
        expected = case["expect"] == "ok"
        if result.ok != expected:
            raise SystemExit(
                f"case {case['equation']} gave ok={result.ok}, expected {expected}"
            )
        row = result.as_dict()
        row["note"] = case.get("note", "")
        rows.append(row)

    units = [
        {"name": u.name, "factor": u.factor, "dimension": u.dimension.format()}
        for u in sorted(UNITS.values(), key=lambda x: x.name)
        if u.name in {"N", "J", "W", "Pa", "Hz", "V", "ohm", "F", "T", "C", "m/s", "m/s2"}
    ]

    data = {
        "cases": rows,
        "consistent": sum(1 for r in rows if r["ok"]),
        "rejected": sum(1 for r in rows if not r["ok"]),
        "units": units,
    }
    text = json.dumps(data, separators=(",", ":"))
    Path(args.out).write_text(text + "\n")
    print(f"wrote {args.out}: {len(rows)} cases, {data['consistent']} consistent")

    if args.index:
        html = Path(args.index).read_text()
        start = html.index('<script id="data" type="application/json">')
        start = html.index(">", start) + 1
        end = html.index("</script>", start)
        Path(args.index).write_text(html[:start] + text + html[end:])
        print(f"rewrote data block in {args.index}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
