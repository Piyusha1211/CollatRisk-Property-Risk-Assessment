import math
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class FinancialStatement:
    period: str
    revenue: float
    cost_of_goods_sold: float
    ebitda: float
    ebit: float
    net_income: float
    total_assets: float
    total_equity: float
    current_assets: float
    inventory: float
    current_liabilities: float
    total_debt: float
    interest_expense: float
    accounts_receivable: float


@dataclass(frozen=True)
class FinancialRatios:
    period: str
    gross_profit_margin: Optional[float]
    ebitda_margin: Optional[float]
    net_profit_margin: Optional[float]
    return_on_assets: Optional[float]
    return_on_equity: Optional[float]
    current_ratio: Optional[float]
    quick_ratio: Optional[float]
    debt_to_equity: Optional[float]
    debt_to_assets: Optional[float]
    interest_coverage: Optional[float]
    asset_turnover: Optional[float]
    receivables_turnover: Optional[float]


@dataclass(frozen=True)
class FinancialRatioChanges:
    gross_profit_margin: Optional[float]
    ebitda_margin: Optional[float]
    net_profit_margin: Optional[float]
    return_on_assets: Optional[float]
    return_on_equity: Optional[float]
    current_ratio: Optional[float]
    quick_ratio: Optional[float]
    debt_to_equity: Optional[float]
    debt_to_assets: Optional[float]
    interest_coverage: Optional[float]
    asset_turnover: Optional[float]
    receivables_turnover: Optional[float]


@dataclass(frozen=True)
class FinancialRatioComparison:
    prior_period: FinancialRatios
    current_period: FinancialRatios
    absolute_changes: FinancialRatioChanges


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


def _validate_statement(
    statement: FinancialStatement,
    *,
    average_total_assets: Optional[float] = None,
    average_total_equity: Optional[float] = None,
) -> FinancialRatios:
    if not isinstance(statement, FinancialStatement):
        raise ValueError("Each period must be a FinancialStatement.")

    if not isinstance(statement.period, str) or not statement.period.strip():
        raise ValueError("Financial statement period cannot be blank.")

    numeric_fields = (
        "revenue",
        "cost_of_goods_sold",
        "ebitda",
        "ebit",
        "net_income",
        "total_assets",
        "total_equity",
        "current_assets",
        "inventory",
        "current_liabilities",
        "total_debt",
        "interest_expense",
        "accounts_receivable",
    )
    values = {
        field: _finite_number(
            f"{statement.period.strip()} {field}",
            getattr(statement, field),
        )
        for field in numeric_fields
    }

    nonnegative_fields = (
        "revenue",
        "cost_of_goods_sold",
        "total_assets",
        "current_assets",
        "inventory",
        "current_liabilities",
        "total_debt",
        "interest_expense",
        "accounts_receivable",
    )
    for field in nonnegative_fields:
        if values[field] < 0:
            raise ValueError(
                f"{statement.period.strip()} {field} cannot be negative."
            )

    if values["inventory"] > values["current_assets"]:
        raise ValueError(
            f"{statement.period.strip()} inventory cannot exceed "
            "current assets."
        )

    revenue = values["revenue"]
    total_assets = values["total_assets"]
    total_equity = values["total_equity"]
    current_assets = values["current_assets"]
    inventory = values["inventory"]
    current_liabilities = values["current_liabilities"]
    total_debt = values["total_debt"]
    interest_expense = values["interest_expense"]

    ratios = {
        "gross_profit_margin": _calculate_ratio(
            "gross profit margin",
            revenue - values["cost_of_goods_sold"],
            revenue,
        ),
        "ebitda_margin": _calculate_ratio(
            "EBITDA margin", values["ebitda"], revenue
        ),
        "net_profit_margin": _calculate_ratio(
            "net profit margin", values["net_income"], revenue
        ),
        "return_on_assets": _calculate_ratio(
            "return on assets",
            values["net_income"],
            total_assets if average_total_assets is None else average_total_assets,
        ),
        "return_on_equity": _calculate_ratio(
            "return on equity",
            values["net_income"],
            total_equity if average_total_equity is None else average_total_equity,
        ),
        "current_ratio": _calculate_ratio(
            "current ratio", current_assets, current_liabilities
        ),
        "quick_ratio": _calculate_ratio(
            "quick ratio",
            current_assets - inventory,
            current_liabilities,
        ),
        "debt_to_equity": _calculate_ratio(
            "debt-to-equity", total_debt, total_equity
        ),
        "debt_to_assets": _calculate_ratio(
            "debt-to-assets", total_debt, total_assets
        ),
        "interest_coverage": _calculate_ratio(
            "interest coverage", values["ebit"], interest_expense
        ),
        "asset_turnover": _calculate_ratio(
            "asset turnover", revenue, total_assets
        ),
        "receivables_turnover": _calculate_ratio(
            "receivables turnover",
            revenue,
            values["accounts_receivable"],
        ),
    }

    return FinancialRatios(
        period=statement.period.strip(),
        **ratios,
    )


def _calculate_ratio(
    name: str,
    numerator: float,
    denominator: float,
) -> Optional[float]:
    if denominator == 0:
        return None

    result = numerator / denominator
    if not math.isfinite(result):
        raise ValueError(f"Calculated {name} is not finite.")
    return result


def compare_financial_ratios(
    *,
    opening_period: FinancialStatement,
    prior_period: FinancialStatement,
    current_period: FinancialStatement,
) -> FinancialRatioComparison:
    """Compare two periods using three consecutive financial statements.

    Ratio values are returned as multiples/decimals (for example, 0.25
    represents a 25% margin). ROA and ROE use average balances: the average
    of opening and prior-period closing balances for the prior period, and
    the average of prior and current closing balances for the current period.
    Absolute changes are current-period minus prior-period ratios; a margin
    change of 0.05 is a 5 percentage-point increase. A ratio is ``None``
    when its denominator is zero; its absolute change is also ``None`` if
    it is undefined in either period.

    Revenue, costs, assets, liabilities, debt, interest expense, inventory,
    and receivables cannot be negative. Earnings and equity may be negative.
    All financial values must use consistent currency and units. Statements
    must be supplied in chronological order: opening, prior, then current.
    """
    statements = (opening_period, prior_period, current_period)
    if any(not isinstance(item, FinancialStatement) for item in statements):
        raise ValueError("Each period must be a FinancialStatement.")

    periods = []
    for statement in statements:
        if not isinstance(statement.period, str) or not statement.period.strip():
            raise ValueError("Financial statement period cannot be blank.")
        periods.append(statement.period.strip())
    if len(set(periods)) != len(periods):
        raise ValueError("Opening, prior, and current periods must have different names.")

    opening_assets = _finite_number(
        f"{periods[0]} total_assets", opening_period.total_assets
    )
    prior_assets = _finite_number(
        f"{periods[1]} total_assets", prior_period.total_assets
    )
    current_assets = _finite_number(
        f"{periods[2]} total_assets", current_period.total_assets
    )
    opening_equity = _finite_number(
        f"{periods[0]} total_equity", opening_period.total_equity
    )
    prior_equity = _finite_number(
        f"{periods[1]} total_equity", prior_period.total_equity
    )
    current_equity = _finite_number(
        f"{periods[2]} total_equity", current_period.total_equity
    )

    average_prior_assets = opening_assets / 2 + prior_assets / 2
    average_current_assets = prior_assets / 2 + current_assets / 2
    average_prior_equity = opening_equity / 2 + prior_equity / 2
    average_current_equity = prior_equity / 2 + current_equity / 2

    _validate_statement(opening_period)
    prior = _validate_statement(
        prior_period,
        average_total_assets=average_prior_assets,
        average_total_equity=average_prior_equity,
    )
    current = _validate_statement(
        current_period,
        average_total_assets=average_current_assets,
        average_total_equity=average_current_equity,
    )

    absolute_changes = {}
    for field in FinancialRatioChanges.__dataclass_fields__:
        prior_value = getattr(prior, field)
        current_value = getattr(current, field)
        absolute_changes[field] = (
            current_value - prior_value
            if prior_value is not None and current_value is not None
            else None
        )
        if (
            absolute_changes[field] is not None
            and not math.isfinite(absolute_changes[field])
        ):
            raise ValueError(
                f"Calculated absolute change in {field} is not finite."
            )

    return FinancialRatioComparison(
        prior_period=prior,
        current_period=current,
        absolute_changes=FinancialRatioChanges(**absolute_changes),
    )
