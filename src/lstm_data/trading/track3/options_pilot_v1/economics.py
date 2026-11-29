"""Explicit two-long-leg economics and optional MODEL_GENERATED European marks."""

from math import ceil, erf, floor, log, sqrt

import numpy as np


def normal_cdf(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


def bs(spot: float, strike: float, tau: float, sigma: float, right: str) -> float:
    if min(spot, strike, sigma) <= 0 or tau < 0 or right not in ("C", "P"):
        raise ValueError("INVALID_MODEL_INPUT")
    if tau == 0:
        return max(spot - strike, 0) if right == "C" else max(strike - spot, 0)
    d1 = (log(spot / strike) + 0.5 * sigma * sigma * tau) / (sigma * sqrt(tau))
    d2 = d1 - sigma * sqrt(tau)
    value = (
        spot * normal_cdf(d1) - strike * normal_cdf(d2)
        if right == "C"
        else strike * normal_cdf(-d2) - spot * normal_cdf(-d1)
    )
    return max(value, 0.0)


def virtual_strikes(spot: float, kind: str) -> tuple[float, float]:
    if spot <= 0:
        raise ValueError("INVALID_SPOT")
    if kind == "A":
        return float(floor(spot + 0.5)), float(floor(spot + 0.5))
    if kind == "B":
        return float(ceil(spot * 1.01)), float(floor(spot * 0.99))
    raise ValueError("INVALID_STRATEGY")


def selection(a: float, benchmark: float, kind: str) -> bool:
    threshold = 1.25 if kind == "A" else 1.5
    return bool(
        np.isfinite(a) and np.isfinite(benchmark) and benchmark > 0 and a / benchmark >= threshold
    )


def concession(price: float, buy: bool, rate: float = 0.05) -> dict:
    if not np.isfinite(price) or price <= 0:
        raise ValueError("INVALID_OPTION_PRICE")
    half = max(0.02, rate * price)
    impact = 0.01 * price
    if not buy:
        half = min(half, price)
        impact = min(impact, max(price - half, 0))
    return {
        "price": price + half + impact if buy else max(0.0, price - half - impact),
        "concession": half,
        "impact": impact,
    }


def package(entry: list[float], exit_prices: list[float], rate: float = 0.05) -> dict:
    if len(entry) != 2 or len(exit_prices) != 2:
        raise ValueError("TWO_LONG_LEGS_REQUIRED")
    en = [concession(v, True, rate) for v in entry]
    ex = [concession(v, False, rate) for v in exit_prices]
    raw_in = 100 * sum(entry)
    raw_out = 100 * sum(exit_prices)
    spread = 100 * sum(v["concession"] for v in en + ex)
    impact = 100 * sum(v["impact"] for v in en + ex)
    debit = 100 * sum(v["price"] for v in en) + 1.30
    credit = 100 * sum(v["price"] for v in ex) - 1.30
    gross = raw_out - raw_in
    net = credit - debit
    if abs(net - (gross - spread - impact - 2.60)) > 1e-8:
        raise ValueError("OPTION_CASH_BRIDGE")
    return {
        "raw_entry_premium": raw_in,
        "raw_exit_value": raw_out,
        "entry_debit": debit,
        "exit_credit": credit,
        "gross_price_PnL": gross,
        "concession": spread,
        "impact": impact,
        "commission": 2.60,
        "net_PnL": net,
        "raw_no_extra_concession_net_after_fees": gross - 2.60,
    }


def quote_reference(
    bid: float, ask: float, bid_size: int, ask_size: int, age: float, buy: bool
) -> float:
    if min(bid, ask) < 0 or ask < bid or bid_size < 1 or ask_size < 1 or age < 0 or age > 5:
        raise ValueError("INVALID_OR_STALE_QUOTE")
    mid = (bid + ask) / 2
    if mid <= 0 or (ask - bid) / mid > 0.20:
        raise ValueError("QUOTE_SPREAD_TOO_WIDE")
    return ask if buy else bid
