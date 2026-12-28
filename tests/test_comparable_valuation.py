import pytest

from src.comparable_valuation import (
    ComparableCompany,
    calculate_comparable_valuation,
)


@pytest.fixture
def sample_peers():
    return [
        ComparableCompany("Company A", 500, 400, 250, 50, 25),
        ComparableCompany("Company B", 800, 650, 400, 80, 40),
        ComparableCompany("Company C", 900, 700, 450, 90, 50),
    ]


def test_calculates_peer_multiples(sample_peers):
    result = calculate_comparable_valuation(
        peers=sample_peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=100,
    )

    assert result.peer_multiples[0].ev_revenue == pytest.approx(2.0)
    assert result.peer_multiples[0].ev_ebitda == pytest.approx(10.0)
    assert result.peer_multiples[0].price_earnings == pytest.approx(16.0)


def test_calculates_median_multiples(sample_peers):
    result = calculate_comparable_valuation(
        peers=sample_peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=100,
    )

    assert result.median_ev_revenue == pytest.approx(2.0)
    assert result.median_ev_ebitda == pytest.approx(10.0)
    assert result.median_price_earnings == pytest.approx(16.0)


def test_calculates_implied_valuations(sample_peers):
    result = calculate_comparable_valuation(
        peers=sample_peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=100,
    )

    assert result.implied_ev_revenue == pytest.approx(600.0)
    assert result.implied_equity_ev_revenue == pytest.approx(500.0)
    assert result.implied_ev_ebitda == pytest.approx(600.0)
    assert result.implied_equity_ev_ebitda == pytest.approx(500.0)
    assert result.implied_equity_price_earnings == pytest.approx(480.0)


def test_excludes_nonpositive_ebitda_and_net_income():
    peers = [
        ComparableCompany("Company A", 500, 400, 250, 50, 25),
        ComparableCompany("Company B", 800, 650, 400, 0, -10),
    ]

    result = calculate_comparable_valuation(
        peers=peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=100,
    )

    assert result.peer_multiples[1].ev_ebitda is None
    assert result.peer_multiples[1].price_earnings is None
    assert result.median_ev_ebitda == pytest.approx(10.0)
    assert result.median_price_earnings == pytest.approx(16.0)


def test_requires_at_least_two_peers(sample_peers):
    with pytest.raises(ValueError, match="At least two"):
        calculate_comparable_valuation(
            peers=sample_peers[:1],
            subject_revenue=300,
            subject_ebitda=60,
            subject_net_income=30,
            subject_net_debt=100,
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("subject_revenue", 0),
        ("subject_revenue", -100),
        ("subject_ebitda", 0),
        ("subject_ebitda", -10),
        ("subject_net_income", 0),
        ("subject_net_income", -5),
    ],
)
def test_rejects_invalid_subject_financials(sample_peers, field, value):
    inputs = {
        "peers": sample_peers,
        "subject_revenue": 300,
        "subject_ebitda": 60,
        "subject_net_income": 30,
        "subject_net_debt": 100,
    }
    inputs[field] = value

    with pytest.raises(ValueError):
        calculate_comparable_valuation(**inputs)


def test_rejects_non_finite_subject_values(sample_peers):
    with pytest.raises(ValueError):
        calculate_comparable_valuation(
            peers=sample_peers,
            subject_revenue=float("nan"),
            subject_ebitda=60,
            subject_net_income=30,
            subject_net_debt=100,
        )


def test_rejects_invalid_peer_financials():
    peers = [
        ComparableCompany("Company A", 500, 400, 250, 50, 25),
        ComparableCompany("Company B", 800, 650, 0, 80, 40),
    ]

    with pytest.raises(ValueError, match="revenue must be positive"):
        calculate_comparable_valuation(
            peers=peers,
            subject_revenue=300,
            subject_ebitda=60,
            subject_net_income=30,
            subject_net_debt=100,
        )


def test_rejects_invalid_peer_type():
    with pytest.raises(ValueError, match="ComparableCompany"):
        calculate_comparable_valuation(
            peers=["Invalid peer", "Another invalid peer"],
            subject_revenue=300,
            subject_ebitda=60,
            subject_net_income=30,
            subject_net_debt=100,
        )


def test_rejects_empty_peer_name():
    peers = [
        ComparableCompany("", 500, 400, 250, 50, 25),
        ComparableCompany("Company B", 800, 650, 400, 80, 40),
    ]

    with pytest.raises(ValueError, match="no company name"):
        calculate_comparable_valuation(
            peers=peers,
            subject_revenue=300,
            subject_ebitda=60,
            subject_net_income=30,
            subject_net_debt=100,
        )


def test_negative_net_debt_is_supported(sample_peers):
    result = calculate_comparable_valuation(
        peers=sample_peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=-50,
    )

    assert result.implied_equity_ev_revenue == pytest.approx(650.0)


def test_result_contains_all_peer_records(sample_peers):
    result = calculate_comparable_valuation(
        peers=sample_peers,
        subject_revenue=300,
        subject_ebitda=60,
        subject_net_income=30,
        subject_net_debt=100,
    )

    assert len(result.peer_multiples) == 3
    assert result.peer_multiples[0].name == "Company A"
