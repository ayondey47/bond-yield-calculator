import math

import pytest

from bondkit import (
    Bond,
    price,
    yield_to_maturity,
    current_yield,
    macaulay_duration,
    modified_duration,
    convexity,
)


def test_par_bond_prices_at_face():
    # When the yield equals the coupon, the bond trades at par.
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert price(b, 0.05) == pytest.approx(1000.0, abs=1e-6)


def test_discount_when_yield_above_coupon():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert price(b, 0.06) < 1000.0


def test_premium_when_yield_below_coupon():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert price(b, 0.04) > 1000.0


def test_known_price_vector():
    # 5% semiannual, 10y, priced at 6% yield => ~925.61 (textbook value).
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert price(b, 0.06) == pytest.approx(925.61, abs=0.01)


def test_ytm_inverts_price():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    p = price(b, 0.064)
    assert yield_to_maturity(b, p) == pytest.approx(0.064, abs=1e-6)


def test_ytm_of_par_bond():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert yield_to_maturity(b, 1000.0) == pytest.approx(0.05, abs=1e-6)


def test_zero_coupon_price():
    # Zero-coupon: price = face / (1+r)^n
    b = Bond(face=1000, coupon_rate=0.0, years=5, freq=1)
    assert price(b, 0.04) == pytest.approx(1000 / 1.04 ** 5, abs=1e-6)


def test_current_yield():
    b = Bond(face=1000, coupon_rate=0.08, years=5, freq=2)
    assert current_yield(b, 800.0) == pytest.approx(0.10, abs=1e-9)


def test_macaulay_less_than_maturity():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert macaulay_duration(b, 0.05) < 10.0


def test_zero_coupon_duration_equals_maturity():
    b = Bond(face=1000, coupon_rate=0.0, years=7, freq=1)
    assert macaulay_duration(b, 0.05) == pytest.approx(7.0, abs=1e-9)


def test_modified_duration_smaller_than_macaulay():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert modified_duration(b, 0.05) < macaulay_duration(b, 0.05)


def test_convexity_positive():
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    assert convexity(b, 0.05) > 0


def test_duration_approximates_price_change():
    # A small yield bump should move price by ~ -ModDur * dY * price.
    b = Bond(face=1000, coupon_rate=0.05, years=10, freq=2)
    y = 0.05
    p0 = price(b, y)
    dy = 0.0001
    approx = -modified_duration(b, y) * dy * p0
    actual = price(b, y + dy) - p0
    assert actual == pytest.approx(approx, rel=0.01)


@pytest.mark.parametrize("bad", [
    dict(face=0),
    dict(coupon_rate=-0.01),
    dict(years=0),
    dict(freq=0),
])
def test_invalid_bond_rejected(bad):
    kwargs = dict(face=1000, coupon_rate=0.05, years=10, freq=2)
    kwargs.update(bad)
    with pytest.raises(ValueError):
        Bond(**kwargs)


def test_negative_price_rejected():
    b = Bond()
    with pytest.raises(ValueError):
        yield_to_maturity(b, -1)
    with pytest.raises(ValueError):
        current_yield(b, 0)


def test_n_periods_rounds():
    assert Bond(years=10, freq=2).n_periods == 20
    assert Bond(years=2.5, freq=4).n_periods == 10
