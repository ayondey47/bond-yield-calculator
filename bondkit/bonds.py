"""Fixed-coupon bond mathematics.

All rates are decimals (0.05 == 5%). Yields and coupons are annual; ``freq`` is
the number of coupon payments per year (2 == semiannual, the U.S. convention).
Cash flows are modelled on whole coupon periods to maturity, which is the
standard textbook approximation and is exact on a coupon date.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Bond:
    """A plain-vanilla fixed-coupon bond.

    face:          redemption (par) value, e.g. 1000
    coupon_rate:   annual coupon rate as a decimal, e.g. 0.05
    years:         years to maturity
    freq:          coupon payments per year (default 2 = semiannual)
    """

    face: float = 1000.0
    coupon_rate: float = 0.05
    years: float = 10.0
    freq: int = 2

    def __post_init__(self) -> None:
        if self.face <= 0:
            raise ValueError("face must be positive")
        if self.coupon_rate < 0:
            raise ValueError("coupon_rate cannot be negative")
        if self.years <= 0:
            raise ValueError("years must be positive")
        if self.freq <= 0:
            raise ValueError("freq must be a positive integer")

    @property
    def n_periods(self) -> int:
        """Number of remaining coupon periods (rounded to the nearest period)."""
        return max(1, round(self.years * self.freq))

    @property
    def coupon_payment(self) -> float:
        """Cash value of a single coupon payment."""
        return self.face * self.coupon_rate / self.freq


def _cashflows(bond: Bond):
    """Yield (period_index, cash_flow) pairs, 1-based period index."""
    n = bond.n_periods
    coupon = bond.coupon_payment
    for t in range(1, n + 1):
        cf = coupon
        if t == n:
            cf += bond.face
        yield t, cf


def price(bond: Bond, ytm: float) -> float:
    """Clean price of *bond* at annual yield *ytm* (decimal)."""
    r = ytm / bond.freq
    total = 0.0
    for t, cf in _cashflows(bond):
        total += cf / (1.0 + r) ** t
    return total


def current_yield(bond: Bond, market_price: float) -> float:
    """Annual coupon income divided by market price."""
    if market_price <= 0:
        raise ValueError("market_price must be positive")
    return (bond.coupon_payment * bond.freq) / market_price


def yield_to_maturity(
    bond: Bond,
    market_price: float,
    *,
    tol: float = 1e-10,
    max_iter: int = 200,
) -> float:
    """Solve for the annual YTM that prices *bond* at *market_price*.

    Uses bisection over a wide bracket, which always converges for a
    monotonically decreasing price/yield curve.
    """
    if market_price <= 0:
        raise ValueError("market_price must be positive")

    lo, hi = -0.999, 10.0  # -99.9% to 1000% annual yield
    p_lo = price(bond, lo) - market_price
    p_hi = price(bond, hi) - market_price
    if p_lo * p_hi > 0:
        raise ValueError("market_price is outside the solvable yield range")

    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        p_mid = price(bond, mid) - market_price
        if abs(p_mid) < tol:
            return mid
        if p_lo * p_mid < 0:
            hi = mid
        else:
            lo, p_lo = mid, p_mid
    return (lo + hi) / 2.0


def macaulay_duration(bond: Bond, ytm: float) -> float:
    """Macaulay duration in years at yield *ytm*."""
    r = ytm / bond.freq
    p = price(bond, ytm)
    weighted = 0.0
    for t, cf in _cashflows(bond):
        weighted += t * cf / (1.0 + r) ** t
    return (weighted / p) / bond.freq


def modified_duration(bond: Bond, ytm: float) -> float:
    """Modified duration: price sensitivity to a 1.0 (100%) yield change."""
    mac = macaulay_duration(bond, ytm)
    return mac / (1.0 + ytm / bond.freq)


def convexity(bond: Bond, ytm: float) -> float:
    """Convexity in years-squared at yield *ytm*."""
    r = ytm / bond.freq
    p = price(bond, ytm)
    total = 0.0
    for t, cf in _cashflows(bond):
        total += cf * t * (t + 1) / (1.0 + r) ** (t + 2)
    return (total / p) / (bond.freq ** 2)
