import math
from dataclasses import dataclass
from statistics import median
from typing import Sequence, Tuple


@dataclass(frozen=True)
class ComparableCompany:
    name: str
    enterprise_value: float
    equity_value: float
    revenue: float
    ebitda: float
    net_income: float


@dataclass(frozen=True)
class PeerMultiples:
    name: str
    ev_revenue: float
    ev_ebitda: float | None
    price_earnings: float | None


@dataclass(frozen=True)
class ComparableValuationResult:
    peer_multiples: Tuple[PeerMultiples, ...]
    median_ev_revenue: float
    median_ev_ebitda: float | None
    median_price_earnings: float | None
    implied_ev_revenue: float
    implied_ev_ebitda: float | None
    implied_equity_ev_revenue: float
    implied_equity_ev_ebitda: float | None
    implied_equity_price_earnings: float | None


def _finite_number(name: str, value: float) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number.")

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite number.") from exc

    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number.")

    return number


def calculate_comparable_valuation(
    *,
    peers: Sequence[ComparableCompany],
    subject_revenue: float,
    subject_ebitda: float,
    subject_net_income: float,
    subject_net_debt: float,
) -> ComparableValuationResult:
    """Calculate relative valuation using comparable-company multiples.

    Monetary inputs and outputs must use the same currency and unit.

    EV/Revenue is calculated for peers with positive revenue.
    EV/EBITDA is calculated for peers with positive EBITDA.
    P/E is calculated for peers with positive net income.

    Negative or zero EBITDA and net income are excluded from their
    respective multiples because those multiples are not meaningful.
    """
    if isinstance(peers, (str, bytes)):
        raise ValueError("Peers must be a sequence of comparable companies.")

    try:
        peer_list = tuple(peers)
    except TypeError as exc:
        raise ValueError(
            "Peers must be a sequence of comparable companies."
        ) from exc

    if len(peer_list) < 2:
        raise ValueError("At least two comparable companies are required.")

    revenue = _finite_number("subject_revenue", subject_revenue)
    ebitda = _finite_number("subject_ebitda", subject_ebitda)
    net_income = _finite_number("subject_net_income", subject_net_income)
    net_debt = _finite_number("subject_net_debt", subject_net_debt)

    if revenue <= 0:
        raise ValueError("Subject revenue must be greater than zero.")

    if ebitda <= 0:
        raise ValueError("Subject EBITDA must be greater than zero.")

    if net_income <= 0:
        raise ValueError("Subject net income must be greater than zero.")

    calculated_multiples = []

    for index, peer in enumerate(peer_list):
        if not isinstance(peer, ComparableCompany):
            raise ValueError(
                f"Peer at index {index} must be a ComparableCompany."
            )

        name = str(peer.name).strip()
        if not name:
            raise ValueError(f"Peer at index {index} has no company name.")

        peer_ev = _finite_number(
            f"{name} enterprise value", peer.enterprise_value
        )
        peer_equity = _finite_number(
            f"{name} equity value", peer.equity_value
        )
        peer_revenue = _finite_number(
            f"{name} revenue", peer.revenue
        )
        peer_ebitda = _finite_number(
            f"{name} EBITDA", peer.ebitda
        )
        peer_net_income = _finite_number(
            f"{name} net income", peer.net_income
        )

        if peer_ev <= 0 or peer_equity <= 0:
            raise ValueError(
                f"{name} enterprise value and equity value must be positive."
            )

        if peer_revenue <= 0:
            raise ValueError(f"{name} revenue must be positive.")

        ev_revenue = peer_ev / peer_revenue
        ev_ebitda = (
            peer_ev / peer_ebitda if peer_ebitda > 0 else None
        )
        price_earnings = (
            peer_equity / peer_net_income
            if peer_net_income > 0 else None
        )

        calculated_multiples.append(
            PeerMultiples(
                name=name,
                ev_revenue=ev_revenue,
                ev_ebitda=ev_ebitda,
                price_earnings=price_earnings,
            )
        )

    median_ev_revenue = median(
        item.ev_revenue for item in calculated_multiples
    )

    valid_ev_ebitda = [
        item.ev_ebitda
        for item in calculated_multiples
        if item.ev_ebitda is not None
    ]

    valid_pe = [
        item.price_earnings
        for item in calculated_multiples
        if item.price_earnings is not None
    ]

    median_ev_ebitda = (
        median(valid_ev_ebitda) if valid_ev_ebitda else None
    )
    median_pe = median(valid_pe) if valid_pe else None

    implied_ev_revenue = revenue * median_ev_revenue
    implied_equity_ev_revenue = implied_ev_revenue - net_debt

    implied_ev_ebitda = (
        ebitda * median_ev_ebitda
        if median_ev_ebitda is not None else None
    )

    implied_equity_ev_ebitda = (
        implied_ev_ebitda - net_debt
        if implied_ev_ebitda is not None else None
    )

    implied_equity_pe = (
        net_income * median_pe if median_pe is not None else None
    )

    results = [
        median_ev_revenue,
        implied_ev_revenue,
        implied_equity_ev_revenue,
    ]

    results.extend(
        value for value in (
            median_ev_ebitda,
            implied_ev_ebitda,
            implied_equity_ev_ebitda,
            median_pe,
            implied_equity_pe,
        )
        if value is not None
    )

    if not all(math.isfinite(value) for value in results):
        raise ValueError("Comparable valuation produced a non-finite result.")

    return ComparableValuationResult(
        peer_multiples=tuple(calculated_multiples),
        median_ev_revenue=median_ev_revenue,
        median_ev_ebitda=median_ev_ebitda,
        median_price_earnings=median_pe,
        implied_ev_revenue=implied_ev_revenue,
        implied_ev_ebitda=implied_ev_ebitda,
        implied_equity_ev_revenue=implied_equity_ev_revenue,
        implied_equity_ev_ebitda=implied_equity_ev_ebitda,
        implied_equity_price_earnings=implied_equity_pe,
    )
