import math
from dataclasses import dataclass
from typing import Sequence, Tuple


@dataclass(frozen=True)
class DCFProjection:
    year: int
    revenue: float
    ebitda: float
    depreciation_and_amortization: float
    ebit: float
    taxes: float
    nopat: float
    capital_expenditure: float
    change_in_working_capital: float
    fcff: float
    discount_factor: float
    present_value_fcff: float


@dataclass(frozen=True)
class DCFResult:
    projections: Tuple[DCFProjection, ...]
    terminal_value: float
    present_value_terminal_value: float
    enterprise_value: float
    net_debt: float
    equity_value: float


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


def _finite_sequence(
    name: str,
    values: Sequence[float],
    expected_length: int = None,
) -> Tuple[float, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a sequence of numeric values.")

    try:
        items = tuple(values)
    except TypeError as exc:
        raise ValueError(
            f"{name} must be a sequence of numeric values."
        ) from exc

    if not items:
        raise ValueError(f"{name} must contain at least one value.")

    if expected_length is not None and len(items) != expected_length:
        raise ValueError(
            f"{name} must contain exactly {expected_length} values."
        )

    return tuple(
        _finite_number(f"{name}[{index}]", value)
        for index, value in enumerate(items)
    )


def _finite_calculation(name: str, value: float, year: int) -> float:
    if not math.isfinite(value):
        raise ValueError(
            f"Calculated {name} is not finite for forecast year {year}."
        )
    return value


def calculate_dcf(
    *,
    base_revenue: float,
    revenue_growth_rates: Sequence[float],
    ebitda_margins: Sequence[float],
    depreciation_and_amortization: Sequence[float],
    tax_rate: float,
    capital_expenditures: Sequence[float],
    change_in_working_capital: Sequence[float],
    wacc: float,
    terminal_growth_rate: float,
    net_debt: float,
) -> DCFResult:
    """Calculate enterprise and equity value using an unlevered FCFF DCF.

    Rates are decimals (for example, 0.10 for 10%). Monetary inputs and
    outputs must use the same currency and unit.

    Taxes are calculated only on positive EBIT. No immediate tax benefit
    is recognized for negative EBIT. Tax loss carryforwards are not modeled.

    Terminal value uses the Gordon Growth Model and requires positive
    terminal-year FCFF. Cash flows are assumed to occur at year-end.
    """
    base_revenue = _finite_number("base_revenue", base_revenue)
    if base_revenue <= 0:
        raise ValueError("base_revenue must be greater than zero.")

    growth_rates = _finite_sequence(
        "revenue_growth_rates", revenue_growth_rates
    )
    forecast_years = len(growth_rates)

    ebitda_margins = _finite_sequence(
        "ebitda_margins", ebitda_margins, forecast_years
    )
    depreciation_and_amortization = _finite_sequence(
        "depreciation_and_amortization",
        depreciation_and_amortization,
        forecast_years,
    )
    capital_expenditures = _finite_sequence(
        "capital_expenditures",
        capital_expenditures,
        forecast_years,
    )
    change_in_working_capital = _finite_sequence(
        "change_in_working_capital",
        change_in_working_capital,
        forecast_years,
    )

    if any(rate <= -1 for rate in growth_rates):
        raise ValueError("Each revenue growth rate must be greater than -1.")

    tax_rate = _finite_number("tax_rate", tax_rate)
    if not 0 <= tax_rate <= 1:
        raise ValueError("tax_rate must be between 0 and 1.")

    if any(value < 0 for value in depreciation_and_amortization):
        raise ValueError(
            "Depreciation and amortization values cannot be negative."
        )

    if any(value < 0 for value in capital_expenditures):
        raise ValueError("Capital expenditure values cannot be negative.")

    wacc = _finite_number("wacc", wacc)
    terminal_growth_rate = _finite_number(
        "terminal_growth_rate", terminal_growth_rate
    )
    if wacc <= 0:
        raise ValueError("wacc must be greater than zero.")
    if terminal_growth_rate <= -1:
        raise ValueError("terminal_growth_rate must be greater than -1.")
    if wacc <= terminal_growth_rate:
        raise ValueError("wacc must be greater than terminal_growth_rate.")

    net_debt = _finite_number("net_debt", net_debt)

    projections = []
    revenue = base_revenue

    for year in range(1, forecast_years + 1):
        revenue = _finite_calculation(
            "revenue",
            revenue * (1 + growth_rates[year - 1]),
            year,
        )
        ebitda = _finite_calculation(
            "EBITDA",
            revenue * ebitda_margins[year - 1],
            year,
        )
        depreciation = depreciation_and_amortization[year - 1]
        ebit = _finite_calculation("EBIT", ebitda - depreciation, year)
        taxes = _finite_calculation(
            "taxes",
            max(ebit, 0.0) * tax_rate,
            year,
        )
        nopat = _finite_calculation("NOPAT", ebit - taxes, year)
        capital_expenditure = capital_expenditures[year - 1]
        working_capital_change = change_in_working_capital[year - 1]
        fcff = _finite_calculation(
            "FCFF",
            nopat
            + depreciation
            - capital_expenditure
            - working_capital_change,
            year,
        )
        discount_factor = _finite_calculation(
            "discount factor",
            (1 + wacc) ** -year,
            year,
        )
        present_value_fcff = _finite_calculation(
            "present value of FCFF",
            fcff * discount_factor,
            year,
        )

        projections.append(DCFProjection(
            year=year,
            revenue=revenue,
            ebitda=ebitda,
            depreciation_and_amortization=depreciation,
            ebit=ebit,
            taxes=taxes,
            nopat=nopat,
            capital_expenditure=capital_expenditure,
            change_in_working_capital=working_capital_change,
            fcff=fcff,
            discount_factor=discount_factor,
            present_value_fcff=present_value_fcff,
        ))

    final_fcff = projections[-1].fcff

    if final_fcff <= 0:
        raise ValueError(
            "Terminal-year FCFF must be greater than zero "
            "for the Gordon Growth terminal value calculation."
        )
    terminal_value = _finite_calculation(
        "terminal value",
        final_fcff
        * (1 + terminal_growth_rate)
        / (wacc - terminal_growth_rate),
        forecast_years,
    )
    present_value_terminal_value = _finite_calculation(
        "present value of terminal value",
        terminal_value * projections[-1].discount_factor,
        forecast_years,
    )
    enterprise_value = _finite_calculation(
        "enterprise value",
        sum(projection.present_value_fcff for projection in projections)
        + present_value_terminal_value,
        forecast_years,
    )
    equity_value = _finite_calculation(
        "equity value",
        enterprise_value - net_debt,
        forecast_years,
    )

    return DCFResult(
        projections=tuple(projections),
        terminal_value=terminal_value,
        present_value_terminal_value=present_value_terminal_value,
        enterprise_value=enterprise_value,
        net_debt=net_debt,
        equity_value=equity_value,
    )
