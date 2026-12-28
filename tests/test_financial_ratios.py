import pytest

from src.financial_ratios import (
    FinancialStatement,
    compare_financial_ratios,
)


@pytest.fixture
def statements():
    opening = FinancialStatement(
        period="FY2024",
        revenue=900,
        cost_of_goods_sold=540,
        ebitda=180,
        ebit=135,
        net_income=90,
        total_assets=700,
        total_equity=350,
        current_assets=280,
        inventory=70,
        current_liabilities=140,
        total_debt=210,
        interest_expense=27,
        accounts_receivable=90,
    )
    prior = FinancialStatement(
        period="FY2025",
        revenue=1000,
        cost_of_goods_sold=600,
        ebitda=200,
        ebit=150,
        net_income=100,
        total_assets=800,
        total_equity=400,
        current_assets=300,
        inventory=80,
        current_liabilities=150,
        total_debt=240,
        interest_expense=30,
        accounts_receivable=100,
    )
    current = FinancialStatement(
        period="FY2026",
        revenue=1200,
        cost_of_goods_sold=720,
        ebitda=300,
        ebit=240,
        net_income=144,
        total_assets=960,
        total_equity=480,
        current_assets=360,
        inventory=90,
        current_liabilities=180,
        total_debt=288,
        interest_expense=40,
        accounts_receivable=120,
    )
    return opening, prior, current


def test_calculates_all_twelve_ratios_for_both_periods(statements):
    opening, prior, current = statements
    result = compare_financial_ratios(
        opening_period=opening,
        prior_period=prior,
        current_period=current,
    )

    assert result.prior_period.gross_profit_margin == pytest.approx(0.4)
    assert result.prior_period.ebitda_margin == pytest.approx(0.2)
    assert result.prior_period.net_profit_margin == pytest.approx(0.1)
    assert result.prior_period.return_on_assets == pytest.approx(100 / 750)
    assert result.prior_period.return_on_equity == pytest.approx(100 / 375)
    assert result.prior_period.current_ratio == pytest.approx(2.0)
    assert result.prior_period.quick_ratio == pytest.approx(220 / 150)
    assert result.prior_period.debt_to_equity == pytest.approx(0.6)
    assert result.prior_period.debt_to_assets == pytest.approx(0.3)
    assert result.prior_period.interest_coverage == pytest.approx(5.0)
    assert result.prior_period.asset_turnover == pytest.approx(1.25)
    assert result.prior_period.receivables_turnover == pytest.approx(10.0)

    assert result.current_period.period == "FY2026"
    assert result.current_period.return_on_assets == pytest.approx(144 / 880)
    assert result.current_period.return_on_equity == pytest.approx(144 / 440)
    assert result.current_period.current_ratio == pytest.approx(2.0)


def test_reports_current_minus_prior_ratio_changes(statements):
    opening, prior, current = statements
    result = compare_financial_ratios(
        opening_period=opening,
        prior_period=prior,
        current_period=current,
    )

    assert result.absolute_changes.ebitda_margin == pytest.approx(0.05)
    assert result.absolute_changes.interest_coverage == pytest.approx(1.0)
    assert result.absolute_changes.current_ratio == pytest.approx(0.0)


def test_zero_denominators_return_none_and_changes_remain_undefined():
    opening = FinancialStatement(
        period="FY2024",
        revenue=0,
        cost_of_goods_sold=0,
        ebitda=0,
        ebit=0,
        net_income=0,
        total_assets=0,
        total_equity=0,
        current_assets=0,
        inventory=0,
        current_liabilities=0,
        total_debt=0,
        interest_expense=0,
        accounts_receivable=0,
    )
    prior = FinancialStatement(
        period="FY2025",
        revenue=0,
        cost_of_goods_sold=0,
        ebitda=0,
        ebit=0,
        net_income=0,
        total_assets=0,
        total_equity=0,
        current_assets=0,
        inventory=0,
        current_liabilities=0,
        total_debt=0,
        interest_expense=0,
        accounts_receivable=0,
    )
    current = FinancialStatement(
        period="FY2026",
        revenue=100,
        cost_of_goods_sold=50,
        ebitda=20,
        ebit=10,
        net_income=5,
        total_assets=100,
        total_equity=50,
        current_assets=40,
        inventory=10,
        current_liabilities=20,
        total_debt=30,
        interest_expense=2,
        accounts_receivable=10,
    )

    result = compare_financial_ratios(
        opening_period=opening,
        prior_period=prior,
        current_period=current,
    )

    assert result.prior_period.gross_profit_margin is None
    assert result.prior_period.return_on_assets is None
    assert result.prior_period.current_ratio is None
    assert result.prior_period.interest_coverage is None
    assert result.prior_period.receivables_turnover is None
    assert result.absolute_changes.gross_profit_margin is None
    assert result.absolute_changes.current_ratio is None
    assert result.absolute_changes.receivables_turnover is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("revenue", float("nan")),
        ("ebit", float("inf")),
        ("net_income", True),
        ("total_assets", None),
        ("interest_expense", float("-inf")),
    ],
)
def test_rejects_non_finite_or_non_numeric_inputs(statements, field, value):
    opening, prior, current = statements
    invalid_current = FinancialStatement(
        **{
            **current.__dict__,
            field: value,
        }
    )

    with pytest.raises(ValueError, match="finite number"):
        compare_financial_ratios(
            opening_period=opening,
            prior_period=prior,
            current_period=invalid_current,
        )


@pytest.mark.parametrize(
    "field",
    [
        "revenue",
        "cost_of_goods_sold",
        "total_assets",
        "current_assets",
        "inventory",
        "current_liabilities",
        "total_debt",
        "interest_expense",
        "accounts_receivable",
    ],
)
def test_rejects_negative_nonnegative_financial_inputs(statements, field):
    opening, prior, current = statements
    invalid_current = FinancialStatement(
        **{
            **current.__dict__,
            field: -1,
        }
    )

    with pytest.raises(ValueError, match="cannot be negative"):
        compare_financial_ratios(
            opening_period=opening,
            prior_period=prior,
            current_period=invalid_current,
        )


def test_allows_negative_earnings_and_equity(statements):
    opening, prior, current = statements
    negative_current = FinancialStatement(
        **{
            **current.__dict__,
            "net_income": -20,
            "total_equity": -100,
            "ebit": -10,
            "ebitda": -5,
        }
    )

    result = compare_financial_ratios(
        opening_period=opening,
        prior_period=prior,
        current_period=negative_current,
    )

    assert result.current_period.net_profit_margin == pytest.approx(-20 / 1200)
    assert result.current_period.return_on_equity == pytest.approx(-20 / 150)


def test_rejects_inventory_greater_than_current_assets(statements):
    opening, prior, current = statements
    invalid_current = FinancialStatement(
        **{
            **current.__dict__,
            "inventory": current.current_assets + 1,
        }
    )

    with pytest.raises(ValueError, match="inventory cannot exceed"):
        compare_financial_ratios(
            opening_period=opening,
            prior_period=prior,
            current_period=invalid_current,
        )


def test_requires_three_distinct_named_periods(statements):
    opening, prior, current = statements

    with pytest.raises(ValueError, match="different names"):
        compare_financial_ratios(
            opening_period=opening,
            prior_period=prior,
            current_period=FinancialStatement(
                **{**current.__dict__, "period": prior.period}
            ),
        )

    with pytest.raises(ValueError, match="cannot be blank"):
        compare_financial_ratios(
            opening_period=FinancialStatement(
                **{**opening.__dict__, "period": " "}
            ),
            prior_period=FinancialStatement(
                **{**prior.__dict__, "period": " "}
            ),
            current_period=current,
        )


def test_rejects_wrong_period_input_type(statements):
    opening, prior, _current = statements

    with pytest.raises(ValueError, match="FinancialStatement"):
        compare_financial_ratios(
            opening_period=opening,
            prior_period=prior,
            current_period="FY2026",
        )
