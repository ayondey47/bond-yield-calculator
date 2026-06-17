#!/usr/bin/env python3
"""Command-line interface for bondkit.

Examples:
    python cli.py price   --face 1000 --coupon 0.05 --years 10 --ytm 0.06
    python cli.py ytm     --face 1000 --coupon 0.05 --years 10 --price 925.61
    python cli.py metrics --face 1000 --coupon 0.05 --years 10 --ytm 0.06
"""
import argparse

from bondkit import (
    Bond,
    price,
    yield_to_maturity,
    current_yield,
    macaulay_duration,
    modified_duration,
    convexity,
)


def _bond_from_args(args) -> Bond:
    return Bond(face=args.face, coupon_rate=args.coupon, years=args.years, freq=args.freq)


def _add_common(p):
    p.add_argument("--face", type=float, default=1000.0, help="par value (default 1000)")
    p.add_argument("--coupon", type=float, default=0.05, help="annual coupon rate, e.g. 0.05")
    p.add_argument("--years", type=float, default=10.0, help="years to maturity")
    p.add_argument("--freq", type=int, default=2, help="coupons per year (default 2)")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Fixed-coupon bond analytics.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_price = sub.add_parser("price", help="price a bond from its yield")
    _add_common(p_price)
    p_price.add_argument("--ytm", type=float, required=True, help="annual yield, e.g. 0.06")

    p_ytm = sub.add_parser("ytm", help="solve yield-to-maturity from a price")
    _add_common(p_ytm)
    p_ytm.add_argument("--price", type=float, required=True, dest="mkt", help="market price")

    p_metrics = sub.add_parser("metrics", help="duration & convexity at a yield")
    _add_common(p_metrics)
    p_metrics.add_argument("--ytm", type=float, required=True, help="annual yield, e.g. 0.06")

    args = parser.parse_args(argv)
    bond = _bond_from_args(args)

    if args.cmd == "price":
        p = price(bond, args.ytm)
        print(f"Price:          {p:,.2f}")
        print(f"Current yield:  {current_yield(bond, p) * 100:.3f}%")
    elif args.cmd == "ytm":
        y = yield_to_maturity(bond, args.mkt)
        print(f"YTM:            {y * 100:.4f}%")
        print(f"Current yield:  {current_yield(bond, args.mkt) * 100:.3f}%")
    elif args.cmd == "metrics":
        print(f"Price:               {price(bond, args.ytm):,.2f}")
        print(f"Macaulay duration:   {macaulay_duration(bond, args.ytm):.4f} yrs")
        print(f"Modified duration:   {modified_duration(bond, args.ytm):.4f}")
        print(f"Convexity:           {convexity(bond, args.ytm):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
