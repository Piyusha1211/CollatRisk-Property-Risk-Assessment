import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from html import escape

from src.risk_scoring import assess_properties
from src.database import save_properties, get_properties
from src.dcf_valuation import calculate_dcf
from src.comparable_valuation import (
    ComparableCompany,
    calculate_comparable_valuation,
)
from src.financial_ratios import (
    FinancialStatement,
    compare_financial_ratios,
)


# ---------------------------------------------------------------------
# 1. PAGE CONFIG
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="CollatRisk | Collateral Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# 2. NOVAPAY-INSPIRED DESIGN SYSTEM
#    Deep slate surfaces, sky-blue accent, Outfit + DM Sans typography.
# ---------------------------------------------------------------------
st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
    :root {
        --bg: #0F1319;
        --surface: #141920;
        --surface-2: #1A2130;
        --surface-3: #1E2838;
        --line: #1E3050;
        --line-2: #2A4060;
        --text: #E4EEF8;
        --muted: #8AAEC8;
        --muted-2: #506070;
        --blue: #4A9EE8;
        --blue-light: #7EC8F0;
        --green: #3DCC8E;
        --amber: #F0B45A;
        --red: #E85A5A;
        --silk: cubic-bezier(.16,1,.3,1);
    }
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 8% 0%, rgba(74,158,232,.10), transparent 34%),
          radial-gradient(ellipse at 95% 22%, rgba(42,106,170,.08), transparent 30%),
          var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(15,19,25,.72); }
    [data-testid="stSidebar"] {
        background:
          radial-gradient(ellipse at 0% 0%, rgba(74,158,232,.12), transparent 42%),
          linear-gradient(180deg, #141B25 0%, #111720 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] * { color: var(--text); }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.25rem; }
    .cr-sidebar-brand {
        display:flex; align-items:center; gap:12px;
        padding:13px 14px; margin-bottom:4px;
        background:linear-gradient(145deg,rgba(26,33,48,.96),rgba(20,25,32,.96));
        border:1px solid var(--line); border-radius:13px;
    }
    .cr-sidebar-mark {
        width:38px; height:38px; display:grid; place-items:center; flex:none;
        border-radius:11px; color:white !important; font:800 18px 'Outfit',sans-serif;
        background:linear-gradient(145deg,#4A9EE8,#2A6AAA);
        box-shadow:0 6px 18px rgba(74,158,232,.22);
    }
    .cr-sidebar-title {
        color:var(--text); font:700 15px 'Outfit',sans-serif;
        letter-spacing:.02em;
    }
    .cr-sidebar-subtitle {
        color:var(--muted); font-size:10px; font-weight:600;
        letter-spacing:.08em; margin-top:2px; text-transform:uppercase;
    }
    [data-testid="stSidebar"] h3 {
        color:var(--blue-light) !important; font-size:.72rem !important;
        letter-spacing:.12em; text-transform:uppercase;
        padding-bottom:.45rem; border-bottom:1px solid var(--line);
    }
    [data-testid="stSidebar"] label {
        color:var(--muted) !important; font-size:.8rem; font-weight:600;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color:var(--muted) !important; font-size:.76rem;
    }
    [data-testid="stSidebar"] hr {
        margin:.35rem 0; border-color:var(--line) !important;
    }
    [data-testid="stSidebar"] [data-baseweb="tag"] {
        background:rgba(74,158,232,.15); border:1px solid var(--line-2);
        border-radius:7px;
    }
    [data-testid="stSidebar"] [data-baseweb="tag"] * { color:var(--text) !important; }
    [data-testid="stSidebar"] [data-baseweb="select"]:focus-within,
    [data-testid="stSidebar"] input:focus {
        border-color:var(--blue) !important;
        box-shadow:0 0 0 2px rgba(74,158,232,.16);
    }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }
    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif !important;
        color: var(--text) !important;
        letter-spacing: -.025em;
    }
    p, label, .stMarkdown, [data-testid="stCaptionContainer"] { color: var(--muted); }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(26,33,48,.96), rgba(20,25,32,.96));
        border: 1px solid var(--line);
        border-radius: 15px;
        padding: 18px 20px;
        transition: transform .55s var(--silk), border-color .55s var(--silk), background .55s var(--silk);
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: var(--line-2);
        background: var(--surface-3);
    }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: .82rem; }
    [data-testid="stMetricValue"] {
        color: var(--text) !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    [data-testid="stMetricDelta"] { font-size: .76rem; }
    .cr-topline {
        display:flex; justify-content:space-between; align-items:center;
        gap:12px; padding:9px 14px; margin-bottom:30px;
        background:rgba(20,25,32,.86); border:1px solid var(--line);
        border-radius:10px; color:var(--muted); font-size:12px;
        letter-spacing:.04em;
    }
    .cr-ticker {
        display:flex; justify-content:space-between; align-items:center; gap:16px;
        padding:8px 12px; margin-bottom:10px; overflow:hidden;
        background:var(--surface); border:1px solid var(--line);
        color:var(--muted); font-size:10px; letter-spacing:.1em;
        text-transform:uppercase;
    }
    .cr-ticker-items { display:flex; align-items:center; gap:22px; white-space:nowrap; }
    .cr-ticker-item { display:flex; align-items:center; gap:7px; }
    .cr-ticker-item strong { color:var(--text); font-weight:600; letter-spacing:0; }
    .cr-ticker-separator { width:4px; height:4px; border-radius:50%; background:var(--blue); }
    .cr-ticker-note { color:var(--blue-light); white-space:nowrap; }
    .cr-dot { display:inline-block; width:7px; height:7px; border-radius:50%;
        background:var(--green); margin-right:8px; box-shadow:0 0 12px rgba(61,204,142,.6); }
    .cr-brand { display:flex; align-items:center; gap:11px; }
    .cr-mark {
        width:34px;height:34px;display:grid;place-items:center;border-radius:10px;
        color:white;font-weight:800;font-family:'Outfit';font-size:17px;
        background:linear-gradient(145deg,#4A9EE8,#2A6AAA);
        box-shadow:0 7px 24px rgba(74,158,232,.2);
    }
    .cr-hero {
        display:grid; grid-template-columns:1.04fr .96fr;
        gap:clamp(28px,5vw,68px); align-items:center;
        min-height:390px; margin:0 0 64px;
        position:relative; isolation:isolate;
    }
    .cr-hero::before {
        content:""; position:absolute; inset:-36px -24px; z-index:-1; pointer-events:none;
        background-image:
          repeating-linear-gradient(45deg,transparent 0,transparent 119px,rgba(74,158,232,.16) 119px,rgba(74,158,232,.16) 120px),
          repeating-linear-gradient(-45deg,transparent 0,transparent 119px,rgba(74,158,232,.16) 119px,rgba(74,158,232,.16) 120px);
        -webkit-mask-image:radial-gradient(ellipse 90% 90% at 0% 0%,#000 0%,transparent 75%);
        mask-image:radial-gradient(ellipse 90% 90% at 0% 0%,#000 0%,transparent 75%);
    }
    .cr-hero-copy { animation:cr-reveal .8s var(--silk) both; }
    .cr-hero-badge {
        display:inline-flex; align-items:center; gap:9px; margin-bottom:22px;
        padding:7px 12px; border:1px solid rgba(74,158,232,.25);
        border-radius:99px; background:rgba(74,158,232,.08);
        color:var(--blue-light); font-size:10px; font-weight:700;
        letter-spacing:.1em; text-transform:uppercase;
    }
    .cr-hero-badge .cr-dot { margin:0; }
    .cr-hero-title {
        font-family:'Outfit',sans-serif; color:var(--text);
        font-size:clamp(40px,5vw,66px); line-height:1.04;
        font-weight:800; letter-spacing:-.035em; margin:0;
    }
    .cr-hero-title span { color:var(--blue-light); }
    .cr-hero-sub { color:var(--muted); font-size:16px; margin-top:18px; max-width:520px; line-height:1.7; }
    .cr-hero-actions { display:flex; align-items:center; gap:12px; margin-top:26px; flex-wrap:wrap; }
    .cr-hero-link {
        display:inline-flex; align-items:center; gap:10px;
        padding:11px 16px; border-radius:8px;
        background:var(--blue); color:#08131E !important;
        font-size:13px; font-weight:700; text-decoration:none;
        transition:transform .5s var(--silk), background .5s var(--silk);
    }
    .cr-hero-link:hover { transform:translateY(-2px); background:var(--blue-light); }
    .cr-hero-note { color:var(--muted-2); font-size:12px; }
    .cr-hero-preview {
        overflow:hidden; background:var(--surface); border:1px solid var(--line);
        border-radius:15px; box-shadow:0 24px 70px rgba(0,0,0,.2);
        animation:cr-reveal .8s .12s var(--silk) both;
        transition:transform .6s var(--silk),border-color .6s var(--silk);
    }
    .cr-hero-preview:hover { transform:translateY(-3px); border-color:var(--line-2); }
    .cr-preview-top {
        display:flex; justify-content:space-between; align-items:center; gap:12px;
        padding:14px 18px; border-bottom:1px solid var(--line);
        background:rgba(26,33,48,.65);
    }
    .cr-preview-brand { color:var(--muted); font-size:9px; font-weight:700; letter-spacing:.13em; }
    .cr-preview-status { color:var(--green); font-size:10px; white-space:nowrap; }
    .cr-preview-body { padding:20px; }
    .cr-preview-heading { color:var(--muted); font-size:11px; }
    .cr-preview-total {
        margin-top:4px; color:var(--text); font:700 clamp(25px,3vw,34px) 'Outfit',sans-serif;
        letter-spacing:-.03em;
    }
    .cr-preview-sub { margin-top:3px; color:var(--muted-2); font-size:11px; }
    .cr-preview-divider { height:1px; margin:18px 0; background:var(--line); }
    .cr-preview-risk-head {
        display:flex; justify-content:space-between; gap:10px; margin-bottom:10px;
        color:var(--muted); font-size:11px;
    }
    .cr-preview-risk-head strong { color:var(--red); font-weight:600; }
    .cr-risk-track { display:flex; gap:3px; height:7px; overflow:hidden; border-radius:99px; background:var(--surface-3); }
    .cr-risk-track span { display:block; min-width:0; }
    .cr-risk-low { background:var(--green); }
    .cr-risk-medium { background:var(--amber); }
    .cr-risk-high { background:var(--red); }
    .cr-preview-legend { display:flex; flex-wrap:wrap; gap:16px; margin-top:13px; }
    .cr-preview-legend-item { display:flex; align-items:center; gap:6px; color:var(--muted); font-size:10px; }
    .cr-preview-legend-item strong { color:var(--text); font-weight:600; }
    .cr-legend-dot { width:6px; height:6px; border-radius:50%; }
    @keyframes cr-reveal {
        from { opacity:0; transform:translateY(12px); }
        to { opacity:1; transform:translateY(0); }
    }
    .cr-panel {
        background:linear-gradient(145deg,rgba(26,33,48,.96),rgba(20,25,32,.96));
        border:1px solid var(--line); border-radius:16px; padding:18px 20px;
        margin-bottom:1.25rem;
    }
    .cr-panel-label { color:var(--muted); font-size:10px; letter-spacing:.14em; text-transform:uppercase; font-weight:700; }
    .cr-panel-value { font-family:'Outfit'; font-size:27px; font-weight:700; color:var(--text); margin-top:5px; }
    .cr-pill {
        display:inline-block; padding:5px 9px; border-radius:99px;
        font-size:11px; font-weight:700; border:1px solid;
    }
    .cr-pill-low { color:var(--green); background:rgba(61,204,142,.08); border-color:rgba(61,204,142,.25); }
    .cr-pill-medium { color:var(--amber); background:rgba(240,180,90,.08); border-color:rgba(240,180,90,.25); }
    .cr-pill-high { color:var(--red); background:rgba(232,90,90,.08); border-color:rgba(232,90,90,.25); }
    .stButton > button, .stDownloadButton > button {
        border-radius:9px; border:1px solid var(--line-2);
        background:rgba(74,158,232,.12); color:var(--text);
        transition:all .35s var(--silk);
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color:var(--blue); color:white; transform:translateY(-2px);
        background:rgba(74,158,232,.2);
    }
    .stTextInput input, .stSelectbox [data-baseweb="select"], .stMultiSelect [data-baseweb="select"],
    .stNumberInput input {
        background:var(--surface-2); color:var(--text); border-color:var(--line);
        border-radius:9px;
    }
    .stTextInput input { color:var(--text) !important; -webkit-text-fill-color:var(--text); }
    .stTextInput input::placeholder { color:var(--muted) !important; opacity:1; }
    [data-testid="stFileUploaderDropzone"] {
        background:var(--surface) !important;
        border:1px dashed var(--line-2) !important;
        border-radius:9px !important;
    }
    [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploaderDropzone"] * {
        color:var(--text) !important;
    }
    [data-testid="stFileUploaderDropzone"] [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzone"] [data-testid="stFileUploaderDropzoneInstructions"] * {
        color:var(--muted) !important;
        opacity:1 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background:rgba(74,158,232,.12) !important;
        border:1px solid var(--line-2) !important;
        color:var(--text) !important;
    }
    [data-testid="stDataFrame"] {
        border:1px solid var(--line); border-radius:12px; overflow:hidden;
    }
    .stTabs [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid var(--line); }
    .stTabs [data-baseweb="tab"] { color:var(--muted); }
    .stTabs [aria-selected="true"] { color:var(--blue-light) !important; }
    hr { border-color:var(--line) !important; }
    div[data-testid="stAlert"] { border-radius:12px; }
    .cr-footer { color:var(--muted-2); font-size:11px; text-align:center; padding:26px 0 8px; }
    @media(max-width: 800px) {
        .block-container { padding-left:1rem; padding-right:1rem; }
        .cr-topline { flex-wrap:wrap; }
        .cr-ticker { align-items:flex-start; flex-direction:column; gap:6px; }
        .cr-ticker-items { flex-wrap:wrap; gap:8px 16px; }
        .cr-hero { grid-template-columns:1fr; gap:32px; min-height:0; margin-bottom:48px; }
        .cr-hero-title { font-size:clamp(40px,9vw,58px); }
        .cr-hero-preview { max-width:620px; width:100%; }
    }
    @media(prefers-reduced-motion: reduce) {
        .cr-hero-copy, .cr-hero-preview { animation:none; }
        .cr-hero-link, .cr-hero-preview { transition:none; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# 3. WORKSPACE NAVIGATION
# ---------------------------------------------------------------------
with st.sidebar:
    st.divider()
    st.subheader("Workspace")
    selected_module = st.radio(
        "Select module",
        [
            "Property Risk Intelligence",
            "Business Valuation (DCF)",
            "Comparable Company Analysis",
            "Financial Ratio Analysis",
        ],
        index=0,
        key="workspace_navigation",
    )

if selected_module == "Comparable Company Analysis":
    st.title("Comparable Company Analysis")
    st.caption("Relative valuation | Trading multiples methodology")

    st.info(
        "Enter financial data for the subject company and at least two "
        "comparable companies. Use the same currency and unit throughout."
    )

    with st.form("comparable_valuation_form"):
        st.subheader("Subject company financials")

        c1, c2 = st.columns(2)

        with c1:
            subject_revenue = st.number_input(
                "Annual revenue",
                min_value=0.01,
                value=300.0,
                step=50.0,
            )
            subject_ebitda = st.number_input(
                "EBITDA",
                min_value=0.01,
                value=60.0,
                step=10.0,
            )

        with c2:
            subject_net_income = st.number_input(
                "Net income",
                min_value=0.01,
                value=30.0,
                step=5.0,
            )
            subject_net_debt = st.number_input(
                "Net debt (negative for net cash)",
                value=100.0,
                step=10.0,
            )

        st.subheader("Comparable company financials")
        peer_inputs = []

        for index in range(1, 4):
            with st.expander(
                f"Comparable company {index}",
                expanded=(index <= 2),
            ):
                name = st.text_input(
                    "Company name",
                    value=f"Company {chr(64 + index)}",
                    key=f"peer_name_{index}",
                )

                c1, c2, c3 = st.columns(3)

                with c1:
                    peer_ev = st.number_input(
                        "Enterprise value",
                        min_value=0.01,
                        value=float(500 * index),
                        step=50.0,
                        key=f"peer_ev_{index}",
                    )
                    peer_equity = st.number_input(
                        "Equity value",
                        min_value=0.01,
                        value=float(400 * index),
                        step=50.0,
                        key=f"peer_equity_{index}",
                    )

                with c2:
                    peer_revenue = st.number_input(
                        "Revenue",
                        min_value=0.01,
                        value=float(250 * index),
                        step=50.0,
                        key=f"peer_revenue_{index}",
                    )
                    peer_ebitda = st.number_input(
                        "EBITDA",
                        value=float(50 * index),
                        step=10.0,
                        key=f"peer_ebitda_{index}",
                    )

                with c3:
                    peer_net_income = st.number_input(
                        "Net income",
                        value=float(25 * index),
                        step=5.0,
                        key=f"peer_income_{index}",
                    )

                peer_inputs.append(
                    {
                        "name": name,
                        "enterprise_value": peer_ev,
                        "equity_value": peer_equity,
                        "revenue": peer_revenue,
                        "ebitda": peer_ebitda,
                        "net_income": peer_net_income,
                    }
                )

        submitted = st.form_submit_button(
            "Calculate comparable valuation",
            type="primary",
            width="stretch",
        )

    if submitted:
        try:
            if sum(
                bool(peer["name"].strip()) for peer in peer_inputs
            ) < 2:
                raise ValueError(
                    "Enter at least two comparable company names."
                )

            peers = [
                ComparableCompany(**peer)
                for peer in peer_inputs
                if peer["name"].strip()
            ]

            result = calculate_comparable_valuation(
                peers=peers,
                subject_revenue=subject_revenue,
                subject_ebitda=subject_ebitda,
                subject_net_income=subject_net_income,
                subject_net_debt=subject_net_debt,
            )

            st.success("Comparable valuation calculated successfully.")

            st.subheader("Peer trading multiples")

            peer_table = pd.DataFrame(
                [vars(peer) for peer in result.peer_multiples]
            ).rename(
                columns={
                    "name": "Company",
                    "ev_revenue": "EV / Revenue",
                    "ev_ebitda": "EV / EBITDA",
                    "price_earnings": "P / E",
                }
            )

            st.dataframe(
                peer_table,
                width="stretch",
                hide_index=True,
            )

            st.subheader("Median peer multiples")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "EV / Revenue",
                f"{result.median_ev_revenue:.2f}x",
            )

            c2.metric(
                "EV / EBITDA",
                (
                    f"{result.median_ev_ebitda:.2f}x"
                    if result.median_ev_ebitda is not None
                    else "N/A"
                ),
            )

            c3.metric(
                "P / E",
                (
                    f"{result.median_price_earnings:.2f}x"
                    if result.median_price_earnings is not None
                    else "N/A"
                ),
            )

            st.subheader("Implied valuation")

            valuation_rows = [
                {
                    "Method": "EV / Revenue",
                    "Implied Enterprise Value": result.implied_ev_revenue,
                    "Implied Equity Value": result.implied_equity_ev_revenue,
                },
                {
                    "Method": "EV / EBITDA",
                    "Implied Enterprise Value": result.implied_ev_ebitda,
                    "Implied Equity Value": result.implied_equity_ev_ebitda,
                },
                {
                    "Method": "P / E",
                    "Implied Enterprise Value": None,
                    "Implied Equity Value": result.implied_equity_price_earnings,
                },
            ]

            st.dataframe(
                pd.DataFrame(valuation_rows),
                width="stretch",
                hide_index=True,
            )

            st.caption(
                "P / E directly estimates equity value. EV-based methods "
                "estimate enterprise value before deducting subject "
                "company net debt."
            )

        except ValueError as error:
            st.error(f"Unable to calculate comparable valuation: {error}")

    st.stop()

if selected_module == "Financial Ratio Analysis":
    st.title("Financial Ratio Analysis")
    st.caption("Financial performance | Three-period comparative analysis")

    st.info(
        "Enter three consecutive financial statements in chronological "
        "order. Use the same currency and units for all periods."
    )
    st.warning(
        "Default values are illustrative placeholders, not actual company "
        "financial data. Replace them before interpreting results."
    )

    statement_fields = [
        ("revenue", "Revenue", 1000.0),
        ("cost_of_goods_sold", "Cost of Goods Sold", 600.0),
        ("ebitda", "EBITDA", 200.0),
        ("ebit", "EBIT", 150.0),
        ("net_income", "Net Income", 100.0),
        ("total_assets", "Total Assets", 1000.0),
        ("total_equity", "Total Equity", 500.0),
        ("current_assets", "Current Assets", 400.0),
        ("inventory", "Inventory", 100.0),
        ("current_liabilities", "Current Liabilities", 200.0),
        ("total_debt", "Total Debt", 300.0),
        ("interest_expense", "Interest Expense", 30.0),
        ("accounts_receivable", "Accounts Receivable", 150.0),
    ]

    def financial_statement_inputs(label, key, defaults=None):
        defaults = defaults or {}
        st.subheader(label)

        period = st.text_input(
            "Period name",
            value=key,
            key=f"{key}_period",
        )

        values = {}
        columns = st.columns(2)

        for index, (field, field_label, default) in enumerate(statement_fields):
            with columns[index % 2]:
                values[field] = st.number_input(
                    field_label,
                    value=float(defaults.get(field, default)),
                    step=10.0,
                    key=f"{key}_{field}",
                )

        return FinancialStatement(period=period, **values)

    with st.form("financial_ratio_analysis_form"):
        with st.expander("Opening period statement", expanded=False):
            opening_statement = financial_statement_inputs(
                "Opening Period",
                "opening",
            )

        with st.expander("Prior period statement", expanded=True):
            prior_statement = financial_statement_inputs(
                "Prior Period",
                "prior",
            )

        with st.expander("Current period statement", expanded=True):
            current_statement = financial_statement_inputs(
                "Current Period",
                "current",
            )

        submitted = st.form_submit_button(
            "Calculate Financial Ratios",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            result = compare_financial_ratios(
                opening_period=opening_statement,
                prior_period=prior_statement,
                current_period=current_statement,
            )

            ratio_labels = {
                "gross_profit_margin": "Gross Profit Margin",
                "ebitda_margin": "EBITDA Margin",
                "net_profit_margin": "Net Profit Margin",
                "return_on_assets": "Return on Assets",
                "return_on_equity": "Return on Equity",
                "current_ratio": "Current Ratio",
                "quick_ratio": "Quick Ratio",
                "debt_to_equity": "Debt-to-Equity",
                "debt_to_assets": "Debt-to-Assets",
                "interest_coverage": "Interest Coverage",
                "asset_turnover": "Asset Turnover",
                "receivables_turnover": "Receivables Turnover",
            }

            percentage_ratios = {
                "gross_profit_margin",
                "ebitda_margin",
                "net_profit_margin",
                "return_on_assets",
                "return_on_equity",
                "debt_to_assets",
            }

            def format_ratio(field, value):
                if value is None:
                    return "N/A"
                if field in percentage_ratios:
                    return f"{value:.2%}"
                return f"{value:.2f}x"

            rows = []

            for field, label in ratio_labels.items():
                prior_value = getattr(result.prior_period, field)
                current_value = getattr(result.current_period, field)
                change = getattr(result.absolute_changes, field)

                rows.append({
                    "Financial Ratio": label,
                    result.prior_period.period: format_ratio(
                        field, prior_value
                    ),
                    result.current_period.period: format_ratio(
                        field, current_value
                    ),
                    "Absolute Change": (
                        "N/A"
                        if change is None
                        else (
                            f"{change * 100:+.2f} pp"
                            if field in percentage_ratios
                            else f"{change:+.2f}x"
                        )
                    ),
                })

            st.success("Financial ratio analysis completed.")

            st.subheader("Comparative Financial Ratios")
            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                width="stretch",
            )

            st.caption(
                "ROA and ROE use average balances. Percentage changes "
                "are shown in percentage points (pp); other changes "
                "are shown as differences in multiples."
            )

        except (ValueError, TypeError) as error:
            st.error(f"Unable to calculate financial ratios: {error}")

    st.stop()

if selected_module == "Business Valuation (DCF)":
    st.title("Business Valuation")
    st.caption("Discounted Cash Flow (DCF) | FCFF methodology")

    st.info(
        "Enter all monetary values in the same currency and unit. "
        "Rates are entered as percentages."
    )

    st.subheader("Valuation assumptions")

    with st.form("dcf_valuation_form"):
        st.markdown("#### Business and financial assumptions")

        col1, col2, col3 = st.columns(3)

        with col1:
            base_revenue = st.number_input(
                "Base-year revenue",
                min_value=0.01,
                value=1000.0,
                step=100.0,
            )

        with col2:
            tax_rate_pct = st.number_input(
                "Tax rate (%)",
                min_value=0.0,
                max_value=100.0,
                value=25.0,
                step=1.0,
            )

        with col3:
            net_debt = st.number_input(
                "Net debt",
                value=100.0,
                step=10.0,
            )

        st.markdown("#### Discount rate assumptions")

        col1, col2 = st.columns(2)

        with col1:
            wacc_pct = st.number_input(
                "WACC (%)",
                min_value=0.01,
                value=10.0,
                step=0.5,
            )

        with col2:
            terminal_growth_pct = st.number_input(
                "Terminal growth rate (%)",
                value=3.0,
                step=0.5,
            )

        st.markdown("#### Five-year operating projections")

        revenue_growth_rates = []
        ebitda_margins = []
        depreciation_values = []
        capex_values = []
        working_capital_values = []

        for year in range(1, 6):
            with st.expander(f"Forecast year {year}", expanded=(year == 1)):
                c1, c2 = st.columns(2)

                with c1:
                    growth = st.number_input(
                        "Revenue growth (%)",
                        value=10.0,
                        step=1.0,
                        key=f"dcf_growth_{year}",
                    )

                    margin = st.number_input(
                        "EBITDA margin (%)",
                        value=20.0,
                        step=1.0,
                        key=f"dcf_margin_{year}",
                    )

                    depreciation = st.number_input(
                        "Depreciation & amortisation",
                        min_value=0.0,
                        value=50.0,
                        step=10.0,
                        key=f"dcf_da_{year}",
                    )

                with c2:
                    capex = st.number_input(
                        "Capital expenditure",
                        min_value=0.0,
                        value=60.0,
                        step=10.0,
                        key=f"dcf_capex_{year}",
                    )

                    working_capital = st.number_input(
                        "Change in working capital",
                        value=10.0,
                        step=10.0,
                        key=f"dcf_nwc_{year}",
                    )

                revenue_growth_rates.append(growth / 100)
                ebitda_margins.append(margin / 100)
                depreciation_values.append(depreciation)
                capex_values.append(capex)
                working_capital_values.append(working_capital)

        submitted = st.form_submit_button(
            "Calculate DCF valuation",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            dcf_result = calculate_dcf(
                base_revenue=base_revenue,
                revenue_growth_rates=revenue_growth_rates,
                ebitda_margins=ebitda_margins,
                depreciation_and_amortization=depreciation_values,
                tax_rate=tax_rate_pct / 100,
                capital_expenditures=capex_values,
                change_in_working_capital=working_capital_values,
                wacc=wacc_pct / 100,
                terminal_growth_rate=terminal_growth_pct / 100,
                net_debt=net_debt,
            )

            st.success("DCF valuation calculated successfully.")

            st.subheader("Valuation results")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Enterprise value",
                f"{dcf_result.enterprise_value:,.2f}",
            )

            c2.metric(
                "Equity value",
                f"{dcf_result.equity_value:,.2f}",
            )

            c3.metric(
                "Terminal value",
                f"{dcf_result.terminal_value:,.2f}",
            )

            st.caption(
                "All valuation results use the same currency and unit "
                "as the inputs."
            )

            st.subheader("Financial projections")

            projection_data = pd.DataFrame(
                [vars(projection) for projection in dcf_result.projections]
            )

            display_projection = projection_data.rename(
                columns={
                    "year": "Forecast Year",
                    "revenue": "Revenue",
                    "ebitda": "EBITDA",
                    "depreciation_and_amortization": "Depreciation & Amortisation",
                    "ebit": "EBIT",
                    "taxes": "Taxes",
                    "nopat": "NOPAT",
                    "capital_expenditure": "Capital Expenditure",
                    "change_in_working_capital": "Change in Working Capital",
                    "fcff": "Free Cash Flow to Firm",
                    "discount_factor": "Discount Factor",
                    "present_value_fcff": "Present Value of FCFF",
                }
            )

            st.dataframe(
                display_projection,
                width="stretch",
                hide_index=True,
            )

            st.subheader("Valuation summary")

            st.write(
                f"Present value of terminal value: "
                f"{dcf_result.present_value_terminal_value:,.2f}"
            )

            st.write(
                f"Net debt: {dcf_result.net_debt:,.2f}"
            )

            st.write(
                f"Enterprise value: {dcf_result.enterprise_value:,.2f}"
            )

            st.write(
                f"Equity value: {dcf_result.equity_value:,.2f}"
            )

        except ValueError as error:
            st.error(f"Unable to calculate DCF: {error}")

    st.stop()

# ---------------------------------------------------------------------
# 4. LOAD + ASSESS DATA
# ---------------------------------------------------------------------
DATA_PATH = Path("data/properties.csv")

with st.sidebar:
    st.markdown(
        """
        <div class="cr-sidebar-brand">
          <div class="cr-sidebar-mark">C</div>
          <div>
            <div class="cr-sidebar-title">COLLATRISK</div>
            <div class="cr-sidebar-subtitle">Portfolio control center</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.subheader("Data source")
    uploaded_file = st.file_uploader("Import property CSV", type=["csv"])
    if uploaded_file is not None:
        try:
            raw_data = pd.read_csv(uploaded_file)
            st.success(f"Loaded {len(raw_data):,} rows from upload")
        except Exception as exc:
            st.error(f"Could not read CSV: {exc}")
            st.stop()
    elif DATA_PATH.exists():
        raw_data = pd.read_csv(DATA_PATH)
        st.caption(f"Using `{DATA_PATH.as_posix()}`")
    else:
        st.error("No input file found. Upload a CSV or add data/properties.csv.")
        st.stop()

try:
    assessed_data = assess_properties(raw_data.copy())
    # Persist the assessed snapshot using the existing database layer.
    save_properties(assessed_data)
except Exception as error:
    st.error(f"Data validation failed: {error}")
    st.stop()

required_display = [
    "property_id", "city",
    "declared_value_lakh", "market_value_lakh",
    "valuation_difference_lakh",
    "valuation_difference_pct",
    "valuation_position",
    "valuation_threshold_triggered",
    "risk_score", "risk_level", "recommendation"
]
missing = [c for c in required_display if c not in assessed_data.columns]
if missing:
    st.error("The assessment output is missing expected columns: " + ", ".join(missing))
    st.stop()

# ---------------------------------------------------------------------
# 5. FILTERS
# ---------------------------------------------------------------------
with st.sidebar:
    st.divider()
    st.subheader("Refine portfolio")
    risk_options = ["Low", "Medium", "High"]
    present_risks = [r for r in risk_options if r in assessed_data["risk_level"].dropna().unique()]
    selected_risk = st.multiselect("Risk category", risk_options, default=present_risks)
    cities = sorted(assessed_data["city"].dropna().astype(str).unique().tolist())
    selected_city = st.multiselect("City", cities, default=cities)
    search_id = st.text_input("Find property ID", placeholder="e.g. P003").strip()
    st.divider()
    st.caption("Filters apply to all dashboard sections.")

filtered_data = assessed_data[
    assessed_data["risk_level"].isin(selected_risk)
    & assessed_data["city"].astype(str).isin(selected_city)
].copy()

if search_id:
    filtered_data = filtered_data[
        filtered_data["property_id"].astype(str).str.contains(search_id, case=False, na=False)
    ]

# ---------------------------------------------------------------------
# 6. KPI OVERVIEW
# ---------------------------------------------------------------------
total = len(filtered_data)
high = int((filtered_data["risk_level"] == "High").sum())
medium = int((filtered_data["risk_level"] == "Medium").sum())
low = int((filtered_data["risk_level"] == "Low").sum())
average_risk = float(filtered_data["risk_score"].mean()) if total else 0.0
portfolio_value = (
    pd.to_numeric(filtered_data["market_value_lakh"], errors="coerce").fillna(0).sum()
    if total else 0
)
high_share = (high / total * 100) if total else 0
low_share = (low / total * 100) if total else 0
medium_share = (medium / total * 100) if total else 0

# ---------------------------------------------------------------------
# HEADER / LIVE PORTFOLIO SNAPSHOT
# ---------------------------------------------------------------------
st.markdown(
    f"""
    <div class="cr-ticker">
      <div class="cr-ticker-items">
        <div class="cr-ticker-item"><span class="cr-ticker-separator"></span>ASSESSED <strong>{len(assessed_data):,}</strong></div>
        <div class="cr-ticker-item"><span class="cr-ticker-separator"></span>IN CURRENT VIEW <strong>{total:,}</strong></div>
        <div class="cr-ticker-item"><span class="cr-ticker-separator"></span>HIGH RISK <strong>{high:,}</strong></div>
      </div>
      <span class="cr-ticker-note">RULE-BASED · DEMO</span>
    </div>
    <div class="cr-topline">
      <div class="cr-brand"><div class="cr-mark">C</div>
        <div><strong style="color:#E4EEF8;font-family:Outfit">COLLATRISK</strong>
        <span style="color:#506070;margin-left:8px">RISK INTELLIGENCE</span></div>
      </div>
      <div><span class="cr-dot"></span>ANALYTICS WORKSPACE&nbsp;&nbsp; / &nbsp;&nbsp;PROTOTYPE</div>
    </div>
    <section class="cr-hero">
      <div class="cr-hero-copy">
        <div class="cr-hero-badge"><span class="cr-dot"></span>Property collateral monitoring</div>
        <div class="cr-hero-title">See the risk behind<br><span>every property.</span></div>
        <div class="cr-hero-sub">A unified view of collateral quality, document completeness, ownership signals and portfolio-level exposure.</div>
        <div class="cr-hero-actions">
          <a class="cr-hero-link" href="#portfolio-overview">Explore portfolio <span aria-hidden="true">↘</span></a>
          <span class="cr-hero-note">Focused insights. Clearer decisions.</span>
        </div>
      </div>
      <div class="cr-hero-preview">
        <div class="cr-preview-top">
          <span class="cr-preview-brand">COLLATRISK / PORTFOLIO</span>
          <span class="cr-preview-status"><span class="cr-dot"></span>Assessment ready</span>
        </div>
        <div class="cr-preview-body">
          <div class="cr-preview-heading">Market value in current view</div>
          <div class="cr-preview-total">₹{portfolio_value:,.1f}<span style="font-size:14px;color:#8AAEC8;font-weight:500"> lakh</span></div>
          <div class="cr-preview-sub">{total:,} properties · {len(assessed_data):,} assessed records</div>
          <div class="cr-preview-divider"></div>
          <div class="cr-preview-risk-head"><span>Risk distribution</span><strong>{high_share:.1f}% high risk</strong></div>
          <div class="cr-risk-track" role="img" aria-label="Risk distribution: {low} low, {medium} medium, {high} high-risk properties">
            <span class="cr-risk-low" style="width:{low_share:.2f}%"></span>
            <span class="cr-risk-medium" style="width:{medium_share:.2f}%"></span>
            <span class="cr-risk-high" style="width:{high_share:.2f}%"></span>
          </div>
          <div class="cr-preview-legend">
            <span class="cr-preview-legend-item"><i class="cr-legend-dot" style="background:#3DCC8E"></i>Low <strong>{low}</strong></span>
            <span class="cr-preview-legend-item"><i class="cr-legend-dot" style="background:#F0B45A"></i>Medium <strong>{medium}</strong></span>
            <span class="cr-preview-legend-item"><i class="cr-legend-dot" style="background:#E85A5A"></i>High <strong>{high}</strong></span>
          </div>
        </div>
      </div>
    </section>
    """,
    unsafe_allow_html=True,
)

st.divider()
st.markdown('<div id="portfolio-overview"></div>', unsafe_allow_html=True)
st.markdown("### Portfolio overview")
st.caption("A live calculation from the currently selected property records — not an external market feed.")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Properties assessed", f"{total:,}")
m2.metric("High risk", f"{high:,}", delta=f"{high_share:.1f}% of view", delta_color="inverse")
m3.metric("Medium risk", f"{medium:,}")
m4.metric("Average risk score", f"{average_risk:.1f}/100")
m5.metric("Market value", f"₹{portfolio_value:,.1f}L")

# ---------------------------------------------------------------------
# 7. ANALYTICS
# ---------------------------------------------------------------------
st.divider()
st.markdown("### Portfolio intelligence")
st.caption("Explore risk composition and compare how exposure is distributed across cities.")

if total:
    left, right = st.columns([0.9, 1.35], gap="large")
    risk_counts = (
        filtered_data["risk_level"].value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
        .rename_axis("Risk level").reset_index(name="Properties")
    )
    palette = {"Low": "#3DCC8E", "Medium": "#F0B45A", "High": "#E85A5A"}
    with left:
        st.markdown('<div class="cr-panel-label">Risk mix</div>', unsafe_allow_html=True)
        fig = px.pie(
            risk_counts, names="Risk level", values="Properties", hole=.68,
            color="Risk level", color_discrete_map=palette,
        )
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          textfont=dict(color="#E4EEF8"),
                          marker=dict(line=dict(color="#141920", width=3)))
        fig.update_layout(
            height=330, margin=dict(l=8,r=8,t=18,b=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8AAEC8", family="DM Sans"),
            showlegend=False,
            annotations=[dict(text=f"<b>{total}</b><br><span style='font-size:11px'>properties</span>",
                              x=.5,y=.5,showarrow=False,font=dict(size=20,color="#E4EEF8"))],
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with right:
        st.markdown('<div class="cr-panel-label">City exposure</div>', unsafe_allow_html=True)
        city_data = (
            filtered_data.groupby(["city", "risk_level"], dropna=False)
            .size().reset_index(name="Properties")
        )
        fig = px.bar(
            city_data, x="city", y="Properties", color="risk_level",
            barmode="stack", category_orders={"risk_level": ["Low", "Medium", "High"]},
            color_discrete_map=palette,
        )
        fig.update_layout(
            height=330, margin=dict(l=8,r=8,t=18,b=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8AAEC8", family="DM Sans"),
            xaxis=dict(title="", showgrid=False, tickangle=-20,
                       tickfont=dict(color="#8AAEC8")),
            yaxis=dict(title=dict(text="Properties", font=dict(color="#E4EEF8", family="DM Sans")),
                       gridcolor="rgba(138,174,200,.12)", zeroline=False,
                       tickfont=dict(color="#8AAEC8")),
            legend_title_text="Risk level",
            legend=dict(
                font=dict(color="#8AAEC8"),
                title=dict(font=dict(color="#E4EEF8", family="DM Sans")),
            ),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
else:
    st.info("No properties match the selected filters. Adjust the filters in the sidebar.")

# ---------------------------------------------------------------------
# 8. RECORDS + INVESTIGATION
# ---------------------------------------------------------------------
st.divider()
tab_records, tab_investigate, tab_alerts = st.tabs(
    ["▤  Property records", "⌕  Property investigation", "⚠  High-risk alerts"]
)

display_columns = [
    "property_id",
    "city",
    "declared_value_lakh",
    "market_value_lakh",
    "valuation_difference_lakh",
    "valuation_difference_pct",
    "valuation_position",
    "valuation_threshold_triggered",
    "risk_score",
    "risk_level",
    "recommendation",
]
with tab_records:
    st.markdown("#### Assessment register")
    st.caption(f"Showing {len(filtered_data):,} of {len(assessed_data):,} assessed records.")
    if total:
        sort_col = st.selectbox(
            "Sort records by", ["risk_score", "market_value_lakh", "city", "property_id"],
            index=0, key="record_sort"
        )
        sort_desc = sort_col in ["risk_score", "market_value_lakh"]
        table_data = filtered_data.sort_values(sort_col, ascending=not sort_desc)
        st.dataframe(
            table_data[display_columns],
            use_container_width=True,
            hide_index=True,
            column_config={
                "declared_value_lakh": st.column_config.NumberColumn("Declared value (₹ lakh)", format="₹%.2f"),
                "market_value_lakh": st.column_config.NumberColumn("Market value (₹ lakh)", format="₹%.2f"),
                "valuation_difference_lakh": st.column_config.NumberColumn(
                    "Difference (₹ lakh)", format="₹%.2f"
                ),
                "valuation_difference_pct": st.column_config.NumberColumn(
                    "Difference (%)", format="%.2f%%"
                ),
                "valuation_position": st.column_config.TextColumn(
                    "Valuation position"
                ),
                "valuation_threshold_triggered": st.column_config.CheckboxColumn(
                    "Above 15% threshold"
                ),
                "risk_score": st.column_config.ProgressColumn("Risk score", min_value=0, max_value=100, format="%d/100"),
                "risk_level": st.column_config.TextColumn("Risk category"),
            },
        )
    else:
        st.info("No records to display.")

with tab_investigate:
    st.markdown("#### Individual property review")
    if total:
        property_ids = filtered_data["property_id"].astype(str).tolist()
        selected_property = st.selectbox("Choose a property", property_ids, key="investigate_property")
        row = filtered_data[filtered_data["property_id"].astype(str) == selected_property].iloc[0]
        score = int(row["risk_score"])
        risk = str(row["risk_level"])
        pill_class = {"Low": "low", "Medium": "medium", "High": "high"}.get(risk, "medium")
        st.markdown(
            f'<div class="cr-panel"><div class="cr-panel-label">Property dossier</div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">'
            f'<div class="cr-panel-value">{escape(str(row["property_id"]))}</div>'
            f'<span class="cr-pill cr-pill-{pill_class}">{escape(risk)} risk</span></div>'
            f'<div style="color:#8AAEC8;margin-top:4px">{escape(str(row["city"]))}</div></div>',
            unsafe_allow_html=True,
        )
        a, b, c = st.columns(3, gap="large")
        a.metric("Risk score", f"{score}/100")
        b.metric("Declared value", f"₹{float(row['declared_value_lakh']):,.2f} lakh")
        c.metric("Market value", f"₹{float(row['market_value_lakh']):,.2f} lakh")
        st.markdown("##### Valuation analysis")

        v1, v2, v3 = st.columns(3, gap="large")

        v1.metric(
            "Absolute difference",
            f"₹{float(row['valuation_difference_lakh']):,.2f} lakh"
        )

        v2.metric(
            "Valuation difference",
            f"{float(row['valuation_difference_pct']):.2f}%"
        )

        v3.metric(
            "Valuation position",
            str(row["valuation_position"])
        )

        if bool(row["valuation_threshold_triggered"]):
            st.warning(
                "Valuation difference exceeds the configured 15% risk threshold."
            )
        else:
            st.success(
                "Valuation difference is within the configured 15% threshold."
            )

        st.markdown("##### Risk indicators")
        reasons = row.get("risk_reasons", "No risk reasons supplied.")
        if isinstance(reasons, (list, tuple, set)):
            for reason in reasons:
                st.markdown(f"- {reason}")
        else:
            st.write(reasons)
        st.markdown("##### Recommended action")
        st.info(str(row.get("recommendation", "No recommendation supplied.")))
        with st.expander("View source property fields"):
            st.json(row.to_dict(), expanded=False)
    else:
        st.info("No property is available for investigation under the current filters.")

with tab_alerts:
    st.markdown("#### Priority review queue")
    high_risk_data = filtered_data[filtered_data["risk_level"] == "High"].copy()
    if not high_risk_data.empty:
        st.error(f"{len(high_risk_data)} high-risk propert{'y' if len(high_risk_data) == 1 else 'ies'} require further review.")
        alert_columns = [
            "property_id",
            "city",
            "risk_score",
            "valuation_difference_pct",
            "valuation_position",
            "valuation_threshold_triggered",
            "recommendation",
        ]

        st.dataframe(
            high_risk_data.sort_values(
                "risk_score", ascending=False
            )[alert_columns],
            column_config={
                "property_id": st.column_config.TextColumn("Property ID"),
                "city": st.column_config.TextColumn("City"),
                "risk_score": st.column_config.NumberColumn(
                    "Risk score", format="%d/100"
                ),
                "valuation_difference_pct": st.column_config.NumberColumn(
                    "Valuation difference", format="%.2f%%"
                ),
                "valuation_position": st.column_config.TextColumn(
                    "Valuation position"
                ),
                "valuation_threshold_triggered": st.column_config.CheckboxColumn(
                    "Above 15% threshold"
                ),
                "recommendation": st.column_config.TextColumn(
                    "Recommended action"
                ),
            },
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("No high-risk properties in this filtered view.")

# ---------------------------------------------------------------------
# 9. EXPORT
# ---------------------------------------------------------------------
st.divider()
st.markdown("### Export portfolio report")
st.caption("Download the full assessed dataset or only the currently filtered view.")
exp1, exp2, exp3 = st.columns([1, 1, 2])
with exp1:
    st.download_button(
        "↓  Download filtered CSV",
        data=filtered_data.to_csv(index=False).encode("utf-8"),
        file_name="collatrisk_filtered_assessment.csv",
        mime="text/csv",
        use_container_width=True,
    )
with exp2:
    st.download_button(
        "↓  Download full CSV",
        data=assessed_data.to_csv(index=False).encode("utf-8"),
        file_name="collatrisk_full_assessment.csv",
        mime="text/csv",
        use_container_width=True,
    )
with exp3:
    st.caption("Reports contain the assessed property fields and rule-based risk outputs.")

st.markdown(
    """
    <div class="cr-footer">
      COLLATRISK · BUSINESS ANALYTICS PROTOTYPE<br>
      For demonstration purposes only. Not a legal verification or loan approval system.
    </div>
    """,
    unsafe_allow_html=True,
)