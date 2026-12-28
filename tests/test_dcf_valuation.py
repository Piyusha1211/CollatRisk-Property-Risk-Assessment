import pytest

from src.dcf_valuation import calculate_dcf


def standard_inputs():
    return {
        "base_revenue": 1000,
        "revenue_growth_rates": [0.10, 0.10],
        "ebitda_margins": [0.20, 0.20],
        "depreciation_and_amortization": [50, 50],
        "tax_rate": 0.25,
        "capital_expenditures": [60, 70],
        "change_in_working_capital": [10, 10],
        "wacc": 0.10,
        "terminal_growth_rate": 0.03,
        "net_debt": 100,
    }


def test_calculates_fcff_terminal_value_enterprise_and_equity_value():
    result = calculate_dcf(**standard_inputs())

    assert len(result.projections) == 2
    assert result.projections[0].revenue == pytest.approx(1100)
    assert result.projections[0].ebitda == pytest.approx(220)
    assert result.projections[0].ebit == pytest.approx(170)
    assert result.projections[0].taxes == pytest.approx(42.5)
    assert result.projections[0].nopat == pytest.approx(127.5)
    assert result.projections[0].fcff == pytest.approx(107.5)
    assert result.projections[0].present_value_fcff == pytest.approx(
        107.5 / 1.1
    )

    assert result.projections[1].revenue == pytest.approx(1210)
    assert result.projections[1].ebitda == pytest.approx(242)
    assert result.projections[1].ebit == pytest.approx(192)
    assert result.projections[1].taxes == pytest.approx(48)
    assert result.projections[1].nopat == pytest.approx(144)
    assert result.projections[1].fcff == pytest.approx(114)

    expected_terminal_value = 114 * (1 + 0.03) / (0.10 - 0.03)
    expected_terminal_pv = expected_terminal_value / (1.10 ** 2)
    expected_enterprise_value = (
        107.5 / 1.10
        + 114 / (1.10 ** 2)
        + expected_terminal_pv
    )

    assert result.terminal_value == pytest.approx(expected_terminal_value)
    assert result.present_value_terminal_value == pytest.approx(
        expected_terminal_pv
    )
    assert result.enterprise_value == pytest.approx(expected_enterprise_value)
    assert result.equity_value == pytest.approx(expected_enterprise_value - 100)


@pytest.mark.parametrize(
    ("wacc", "terminal_growth_rate"),
    [(0.03, 0.03), (0.02, 0.03)],
)
def test_requires_wacc_to_exceed_terminal_growth(wacc, terminal_growth_rate):
    inputs = standard_inputs()
    inputs["wacc"] = wacc
    inputs["terminal_growth_rate"] = terminal_growth_rate

    with pytest.raises(ValueError, match="wacc must be greater"):
        calculate_dcf(**inputs)


def test_rejects_forecast_assumptions_with_different_horizons():
    inputs = standard_inputs()
    inputs["capital_expenditures"] = [60]

    with pytest.raises(ValueError, match="capital_expenditures must contain"):
        calculate_dcf(**inputs)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("base_revenue", 0, "base_revenue must be greater"),
        ("revenue_growth_rates", [-1, 0.1], "growth rate must be greater"),
        ("tax_rate", 1.1, "tax_rate must be between"),
        ("capital_expenditures", [-1, 70], "cannot be negative"),
        ("depreciation_and_amortization", [50, -1], "cannot be negative"),
        ("wacc", 0, "wacc must be greater"),
    ],
)
def test_rejects_invalid_financial_assumptions(field, value, message):
    inputs = standard_inputs()
    inputs[field] = value

    with pytest.raises(ValueError, match=message):
        calculate_dcf(**inputs)


def test_negative_change_in_working_capital_is_supported():
    inputs = standard_inputs()
    inputs["change_in_working_capital"] = [-5, -5]

    result = calculate_dcf(**inputs)

    assert result.projections[0].fcff == pytest.approx(122.5)


def test_negative_ebit_does_not_create_immediate_tax_benefit():
    inputs = standard_inputs()
    inputs["ebitda_margins"] = [0.02, 0.20]
    inputs["depreciation_and_amortization"] = [100, 50]

    result = calculate_dcf(**inputs)
    first_year = result.projections[0]

    assert first_year.ebit < 0
    assert first_year.taxes == 0
    assert first_year.nopat == first_year.ebit


@pytest.mark.parametrize("terminal_fcff", [0, -1])
def test_rejects_non_positive_terminal_year_fcff(terminal_fcff):
    inputs = standard_inputs()

    inputs["capital_expenditures"][1] = (
        144 + 50 - 10 - terminal_fcff
    )

    with pytest.raises(
        ValueError,
        match="Terminal-year FCFF must be greater than zero",
    ):
        calculate_dcf(**inputs)


def test_accepts_negative_equity_value_when_net_debt_exceeds_enterprise_value():
    inputs = standard_inputs()
    inputs["net_debt"] = 100000

    result = calculate_dcf(**inputs)

    assert result.equity_value < 0
