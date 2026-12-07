#!/usr/bin/env python3
"""Aggregate a sales CSV into profit by product line, product, month, or platform.

Expected input columns:
  date (YYYY-MM-DD), business, product, platform, gross, fee, cost, units
profit = gross - fee - cost
Rows with a blank or non-numeric 'gross' are counted as 'unavailable' and excluded.

Example:
  python3 sales_aggregate.py sales.csv --by business
"""
import sys, csv, argparse, collections


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--by", default="business", choices=["business", "product", "month", "platform"])
    a = ap.parse_args()
    agg = collections.defaultdict(lambda: dict(gross=0.0, fee=0.0, cost=0.0, units=0.0, n=0))
    unavailable = 0
    with open(a.csv, encoding="utf-8", newline="") as fp:
        for r in csv.DictReader(fp):
            key = (r.get("date") or "")[:7] if a.by == "month" else r.get(a.by, "?")
            g, f, c, u = (num(r.get(k)) for k in ("gross", "fee", "cost", "units"))
            if g is None:
                unavailable += 1
                continue
            d = agg[key]
            d["gross"] += g
            d["fee"] += f or 0
            d["cost"] += c or 0
            d["units"] += u or 0
            d["n"] += 1
    print(f"{a.by},orders,units,gross,fee,cost,profit")
    for k, d in sorted(agg.items()):
        profit = d["gross"] - d["fee"] - d["cost"]
        print(f"{k},{d['n']},{d['units']:.0f},{d['gross']:.2f},{d['fee']:.2f},{d['cost']:.2f},{profit:.2f}")
    if unavailable:
        print(f"# unavailable (missing gross): {unavailable} row(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
