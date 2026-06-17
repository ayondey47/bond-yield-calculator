# Bond Yield Calculator

[![tests](https://github.com/ayondey47/bond-yield-calculator/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/bond-yield-calculator/actions/workflows/tests.yml)

Dependency-free fixed-income analytics for plain-vanilla coupon bonds: **price
from yield**, **yield-to-maturity** (solved by bisection), **current yield**,
and the risk measures **Macaulay duration**, **modified duration**, and
**convexity**.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/bond-yield-calculator.git
cd bond-yield-calculator
```

## Usage

```bash
# Price a 5% semiannual 10-year bond at a 6% yield
python cli.py price --face 1000 --coupon 0.05 --years 10 --ytm 0.06
#   Price:          925.61
#   Current yield:  5.402%

# Recover the yield from that price
python cli.py ytm --face 1000 --coupon 0.05 --years 10 --price 925.61
#   YTM:            6.0000%

# Duration & convexity at a given yield
python cli.py metrics --coupon 0.05 --years 10 --ytm 0.06
#   Macaulay duration:   7.8950 yrs
#   Modified duration:   7.6650
#   Convexity:           71.7854
```

Rates are decimals (`0.05` = 5%). `--freq` is coupons per year (default `2`,
the U.S. semiannual convention; use `1` for annual, `0` coupon for a
zero-coupon bond).

## Library use

```python
from bondkit import Bond, price, yield_to_maturity, modified_duration

b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
price(b, 0.06)                 # 925.61
yield_to_maturity(b, 925.61)   # 0.06
modified_duration(b, 0.06)     # 7.66  (price falls ~7.66% per +100bp)
```

## Notes & assumptions

- Cash flows are modelled on whole coupon periods to maturity (exact on a coupon
  date) — the standard textbook approximation, with no accrued-interest /
  settlement-date day-count adjustment.
- YTM is found by bisection over a wide bracket, so it always converges for the
  monotonic price/yield relationship of an option-free bond.

## Tests

```bash
python -m pytest
```

19 tests cover par/premium/discount pricing, a known textbook price vector,
price↔YTM inversion, zero-coupon edge cases, the duration/price-change
approximation, convexity sign, and input validation.

## License

MIT — see [LICENSE](LICENSE).
