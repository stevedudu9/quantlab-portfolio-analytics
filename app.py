import base64
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


TRADING_DAYS = 252
RISK_FREE_RATE = 0.02


st.set_page_config(
    page_title="QuantLab - Financial Risk & Portfolio Analytics",
    page_icon=":chart_with_upwards_trend:",
    layout="wide",
)


def style_app():
    st.markdown(
        """
        <style>
        .main .block-container { padding-top: 1.2rem; max-width: 1380px; }
        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #d9e2ec;
            border-radius: 8px;
            padding: 12px 14px;
        }
        .ql-note {
            background: #f6f8fb;
            border: 1px solid #d9e2ec;
            border-radius: 8px;
            padding: 12px 14px;
            color: #243447;
        }
        .ql-warning {
            background: #fff7ed;
            border: 1px solid #fed7aa;
            border-radius: 8px;
            padding: 12px 14px;
            color: #7c2d12;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def money(value):
    return f"${value:,.0f}"


def pct(value):
    if pd.isna(value) or np.isinf(value):
        return "n/a"
    return f"{value * 100:,.2f}%"


def load_csv(file):
    df = pd.read_csv(file)
    df.columns = [str(c).strip() for c in df.columns]
    date_col = next((c for c in df.columns if c.lower() == "date"), None)
    if date_col is None:
        raise ValueError(f"{file.name} does not contain a Date column.")
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col]).sort_values(date_col).set_index(date_col)
    return df


def uploaded_prices(files):
    price_frames = []
    diagnostics = []

    for file in files:
        raw = load_csv(file)
        numeric = raw.apply(pd.to_numeric, errors="coerce")
        lower_cols = {c.lower(): c for c in numeric.columns}

        if "close" in lower_cols or "adjusted close" in lower_cols or "adj close" in lower_cols:
            close_col = lower_cols.get("adjusted close") or lower_cols.get("adj close") or lower_cols.get("close")
            symbol = raw.get("Symbol", pd.Series(dtype="object"))
            if len(symbol.dropna()) > 0:
                asset_name = str(symbol.dropna().iloc[0]).upper()
            else:
                asset_name = file.name.rsplit(".", 1)[0].upper()
            price_frames.append(numeric[[close_col]].rename(columns={close_col: asset_name}))
        else:
            wide = numeric.dropna(axis=1, how="all")
            price_frames.append(wide)

        diagnostics.append(
            {
                "file": file.name,
                "rows": len(raw),
                "columns": len(raw.columns),
                "missing_values": int(raw.isna().sum().sum()),
                "duplicate_dates": int(raw.index.duplicated().sum()),
            }
        )

    prices = pd.concat(price_frames, axis=1).sort_index()
    prices = prices.loc[:, ~prices.columns.duplicated()]
    required_observations = min(len(prices), max(3, int(len(prices) * 0.4)))
    prices = prices.dropna(axis=1, thresh=required_observations)
    prices = prices.ffill().dropna()
    return prices, pd.DataFrame(diagnostics)


def sample_prices():
    path = "data/sample_prices.csv"
    try:
        return pd.read_csv(path, parse_dates=["Date"]).set_index("Date")
    except FileNotFoundError:
        dates = pd.bdate_range("2021-01-01", periods=760)
        rng = np.random.default_rng(42)
        assets = {
            "AAPL": (0.00055, 0.018),
            "MSFT": (0.00050, 0.016),
            "NVDA": (0.00085, 0.028),
            "TSLA": (0.00070, 0.034),
            "SPY": (0.00035, 0.011),
        }
        data = {}
        for name, (mu, sigma) in assets.items():
            daily = rng.normal(mu, sigma, len(dates))
            data[name] = 100 * np.exp(np.cumsum(daily))
        return pd.DataFrame(data, index=dates)


def normalize_weights(weights):
    values = np.array(weights, dtype=float)
    total = values.sum()
    if total <= 0:
        return np.repeat(1 / len(values), len(values))
    return values / total


def portfolio_series(returns, weights, initial_value):
    port_returns = returns.dot(weights)
    growth = (1 + port_returns).cumprod() * initial_value
    return port_returns, growth


def max_drawdown(series):
    running_max = series.cummax()
    drawdown = series / running_max - 1
    return drawdown.min(), drawdown


def performance_metrics(port_returns, growth, risk_free_rate):
    daily_rf = (1 + risk_free_rate) ** (1 / TRADING_DAYS) - 1
    downside = port_returns[port_returns < daily_rf]
    total_return = growth.iloc[-1] / growth.iloc[0] - 1
    years = max((growth.index[-1] - growth.index[0]).days / 365.25, 1 / TRADING_DAYS)
    annual_return = (1 + total_return) ** (1 / years) - 1
    annual_vol = port_returns.std() * np.sqrt(TRADING_DAYS)
    sharpe = (annual_return - risk_free_rate) / annual_vol if annual_vol else np.nan
    downside_dev = downside.std() * np.sqrt(TRADING_DAYS)
    sortino = (annual_return - risk_free_rate) / downside_dev if downside_dev else np.nan
    mdd, drawdown = max_drawdown(growth)
    calmar = annual_return / abs(mdd) if mdd else np.nan
    return {
        "total_return": total_return,
        "annual_return": annual_return,
        "annual_volatility": annual_vol,
        "variance": port_returns.var(),
        "sharpe": sharpe,
        "sortino": sortino,
        "calmar": calmar,
        "max_drawdown": mdd,
        "drawdown": drawdown,
    }


def var_metrics(port_returns, confidence):
    alpha = 1 - confidence
    historical_var = -np.quantile(port_returns, alpha)
    mean = port_returns.mean()
    std = port_returns.std()
    z_table = {0.90: 1.2816, 0.95: 1.6449, 0.99: 2.3263}
    z = z_table.get(round(confidence, 2), 1.6449)
    parametric_var = -(mean - z * std)
    tail = port_returns[port_returns <= np.quantile(port_returns, alpha)]
    cvar = -tail.mean()
    return historical_var, parametric_var, cvar


def optimize_portfolio(returns, risk_free_rate, simulations=7000):
    rng = np.random.default_rng(7)
    mean_returns = returns.mean() * TRADING_DAYS
    cov = returns.cov() * TRADING_DAYS
    assets = returns.columns
    records = []

    for _ in range(simulations):
        weights = rng.random(len(assets))
        weights = weights / weights.sum()
        ret = float(np.dot(weights, mean_returns))
        vol = float(np.sqrt(weights.T @ cov.values @ weights))
        sharpe = (ret - risk_free_rate) / vol if vol else np.nan
        records.append([ret, vol, sharpe, *weights])

    cols = ["return", "volatility", "sharpe", *assets]
    frontier = pd.DataFrame(records, columns=cols)
    max_sharpe = frontier.loc[frontier["sharpe"].idxmax()]
    min_variance = frontier.loc[frontier["volatility"].idxmin()]
    return frontier, max_sharpe, min_variance


def frontier_curve(frontier, bins=35):
    df = frontier.sort_values(["volatility", "return"]).copy()
    df["return_bin"] = pd.cut(df["return"], bins=bins)
    curve = df.loc[df.groupby("return_bin", observed=True)["volatility"].idxmin()]
    return curve.sort_values("volatility")


def asset_risk_return(returns):
    asset_returns = returns.mean() * TRADING_DAYS
    asset_vol = returns.std() * np.sqrt(TRADING_DAYS)
    return pd.DataFrame(
        {
            "Asset": returns.columns,
            "return": asset_returns.values,
            "volatility": asset_vol.values,
        }
    )


def summarize_portfolio(label, weights, returns, initial_value, risk_free_rate):
    port_returns, growth = portfolio_series(returns, weights, initial_value)
    metrics = performance_metrics(port_returns, growth, risk_free_rate)
    return {
        "Portfolio": label,
        "Annual Return": metrics["annual_return"],
        "Annual Volatility": metrics["annual_volatility"],
        "Sharpe Ratio": metrics["sharpe"],
        "Sortino Ratio": metrics["sortino"],
        "Max Drawdown": metrics["max_drawdown"],
        "Ending Value": growth.iloc[-1],
    }


def comparison_table(returns, current_weights, max_sharpe, min_variance, initial_value, risk_free_rate):
    equal_weights = pd.Series(np.repeat(1 / len(returns.columns), len(returns.columns)), index=returns.columns)
    rows = [
        summarize_portfolio("Current/User Portfolio", current_weights, returns, initial_value, risk_free_rate),
        summarize_portfolio("Equal Weight", equal_weights, returns, initial_value, risk_free_rate),
        summarize_portfolio("Maximum Sharpe", max_sharpe[returns.columns].astype(float), returns, initial_value, risk_free_rate),
        summarize_portfolio("Minimum Variance", min_variance[returns.columns].astype(float), returns, initial_value, risk_free_rate),
    ]
    return pd.DataFrame(rows)


def scenario_results(weights, initial_value, shocks):
    rows = []

    for name, shock_map in shocks:
        impact = sum(float(weights.get(asset, 0)) * shock for asset, shock in shock_map.items())
        rows.append(
            {
                "Scenario": name,
                "Portfolio Impact": impact,
                "Estimated Value": initial_value * (1 + impact),
                "Estimated P/L": initial_value * impact,
            }
        )

    return pd.DataFrame(rows)


def monte_carlo(port_returns, initial_value, days, paths):
    rng = np.random.default_rng(99)
    mu = port_returns.mean()
    sigma = port_returns.std()
    simulated = rng.normal(mu, sigma, size=(days, paths))
    values = initial_value * np.cumprod(1 + simulated, axis=0)
    return pd.DataFrame(values)


def insight_text(metrics, weights, asset_returns, corr, var_95, cvar_95):
    best_asset = asset_returns.mean().idxmax()
    weakest_asset = asset_returns.mean().idxmin()
    concentration = weights.max()
    avg_corr = corr.where(~np.eye(len(corr), dtype=bool)).stack().mean()

    risk_label = "low"
    if metrics["annual_volatility"] > 0.30 or abs(metrics["max_drawdown"]) > 0.35:
        risk_label = "high"
    elif metrics["annual_volatility"] > 0.18 or abs(metrics["max_drawdown"]) > 0.20:
        risk_label = "moderate"

    diversification = "well diversified"
    if concentration > 0.45 or avg_corr > 0.75:
        diversification = "concentrated"
    elif concentration > 0.30 or avg_corr > 0.55:
        diversification = "moderately diversified"

    return [
        f"The portfolio produced an annualized return of {pct(metrics['annual_return'])} with annualized volatility of {pct(metrics['annual_volatility'])}.",
        f"Risk currently screens as {risk_label}; the observed maximum drawdown is {pct(metrics['max_drawdown'])}.",
        f"At 95% confidence, the estimated one-day historical VaR is {pct(var_95)} and expected shortfall is {pct(cvar_95)}.",
        f"Diversification appears {diversification}; the largest allocation is {pct(concentration)} and average pairwise correlation is {avg_corr:.2f}.",
        f"The strongest recent contributor by average daily return is {best_asset}, while the weakest is {weakest_asset}.",
        "A practical next step is to compare the current allocation with the maximum Sharpe and minimum variance portfolios before making changes.",
    ]


def html_report(prices, weights, metrics, var_rows, insights, comparison, scenarios):
    allocation_rows = "".join(
        f"<tr><td>{asset}</td><td>{weight:.2%}</td></tr>"
        for asset, weight in weights.items()
    )
    var_html = var_rows.to_html(index=False, classes="table", border=0)
    comparison_html = comparison.to_html(index=False, classes="table", border=0)
    scenarios_html = scenarios.to_html(index=False, classes="table", border=0)
    insight_items = "".join(f"<li>{item}</li>" for item in insights)
    executive_summary = (
        f"Portfolio expected annual return is {pct(metrics['annual_return'])} with annualized volatility of "
        f"{pct(metrics['annual_volatility'])}. The portfolio has a Sharpe Ratio of {metrics['sharpe']:.2f}, "
        f"with a maximum historical drawdown of {pct(metrics['max_drawdown'])}. At 95% confidence, historical "
        f"one-day VaR is {pct(var_rows.loc[var_rows['Method'].eq('Historical VaR'), 'Daily'].iloc[0])}."
    )
    return f"""
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8">
      <title>QuantLab Portfolio Report</title>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 36px; color: #1f2937; }}
        h1, h2 {{ color: #0f172a; }}
        .summary {{ background: #eef6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 16px; line-height: 1.5; }}
        .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
        .metric {{ border: 1px solid #dbe3ef; border-radius: 8px; padding: 12px; }}
        .metric strong {{ display: block; font-size: 20px; margin-top: 6px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 10px 0 22px; }}
        th, td {{ border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; }}
      </style>
    </head>
    <body>
      <h1>QuantLab Portfolio Report</h1>
      <p>Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
      <h2>Executive Summary</h2>
      <p class="summary">{executive_summary}</p>
      <div class="grid">
        <div class="metric">Annual Return<strong>{pct(metrics['annual_return'])}</strong></div>
        <div class="metric">Annual Volatility<strong>{pct(metrics['annual_volatility'])}</strong></div>
        <div class="metric">Sharpe Ratio<strong>{metrics['sharpe']:.2f}</strong></div>
        <div class="metric">Max Drawdown<strong>{pct(metrics['max_drawdown'])}</strong></div>
      </div>
      <h2>Portfolio Allocation</h2>
      <table><tr><th>Asset</th><th>Weight</th></tr>{allocation_rows}</table>
      <h2>Portfolio Comparison</h2>
      {comparison_html}
      <h2>Scenario Analysis</h2>
      {scenarios_html}
      <h2>Value at Risk</h2>
      {var_html}
      <h2>Automated Insights</h2>
      <ul>{insight_items}</ul>
      <h2>Dataset</h2>
      <p>{len(prices):,} observations across {len(prices.columns)} assets from {prices.index.min().date()} to {prices.index.max().date()}.</p>
    </body>
    </html>
    """


style_app()

st.title("QuantLab")
st.caption("Financial Risk & Portfolio Analytics")

with st.sidebar:
    st.header("Data")
    files = st.file_uploader(
        "Upload CSV price data",
        type=["csv"],
        accept_multiple_files=True,
        help="Use one wide CSV with Date plus asset price columns, or multiple OHLC files with Date and Close columns.",
    )
    use_sample = st.toggle("Use sample portfolio", value=not files)
    initial_value = st.number_input("Initial portfolio value", min_value=1000, value=100000, step=5000)
    risk_free_rate = st.slider("Risk-free rate", 0.0, 0.08, RISK_FREE_RATE, 0.005)
    confidence = st.selectbox("VaR confidence", [0.90, 0.95, 0.99], index=1)
    mc_days = st.slider("Simulation horizon", 30, 756, 252, 21)
    mc_paths = st.slider("Monte Carlo paths", 250, 5000, 1500, 250)

try:
    if files and not use_sample:
        prices, diagnostics = uploaded_prices(files)
    else:
        prices = sample_prices()
        diagnostics = pd.DataFrame(
            [{"file": "sample_prices.csv", "rows": len(prices), "columns": len(prices.columns), "missing_values": 0, "duplicate_dates": 0}]
        )
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

if prices.empty or len(prices.columns) < 2:
    st.warning("QuantLab needs at least two assets with valid price history.")
    st.stop()

returns = prices.pct_change().dropna()
assets = list(returns.columns)

st.sidebar.header("Portfolio")
mode = st.sidebar.radio("Weighting method", ["Equal weight", "Custom weight"], horizontal=True)
if mode == "Equal weight":
    weight_values = np.repeat(1 / len(assets), len(assets))
else:
    raw_weights = []
    for asset in assets:
        raw_weights.append(st.sidebar.number_input(f"{asset} weight", min_value=0.0, value=1.0, step=0.5))
    weight_values = normalize_weights(raw_weights)

weights = pd.Series(weight_values, index=assets)
port_returns, growth = portfolio_series(returns, weights, initial_value)
metrics = performance_metrics(port_returns, growth, risk_free_rate)
hist_var, param_var, cvar = var_metrics(port_returns, confidence)
var_95, _, cvar_95 = var_metrics(port_returns, 0.95)
frontier, max_sharpe, min_variance = optimize_portfolio(returns, risk_free_rate)
comparison = comparison_table(returns, weights, max_sharpe, min_variance, initial_value, risk_free_rate)

default_shocks = [
    ("Largest holding drops 20%", {weights.idxmax(): -0.20}),
    ("Technology shock: AAPL/MSFT/NVDA/TSLA drop 15%", {asset: -0.15 for asset in assets if asset in {"AAPL", "MSFT", "NVDA", "TSLA"}}),
    ("Interest-rate shock: broad portfolio reprices down 8%", {asset: -0.08 for asset in assets}),
]
scenario_table = scenario_results(weights, initial_value, default_shocks)

tabs = st.tabs(
    [
        "Portfolio",
        "Data Exploration",
        "Returns",
        "Risk",
        "VaR",
        "Optimization",
        "Comparison",
        "Scenarios",
        "Monte Carlo",
        "Insights",
        "Report",
    ]
)

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Portfolio Value", money(growth.iloc[-1]), pct(growth.iloc[-1] / initial_value - 1))
    c2.metric("Annual Return", pct(metrics["annual_return"]))
    c3.metric("Annual Volatility", pct(metrics["annual_volatility"]))
    c4.metric("Sharpe Ratio", f"{metrics['sharpe']:.2f}")

    left, right = st.columns([1.15, 0.85])
    with left:
        alloc = weights.reset_index()
        alloc.columns = ["Asset", "Weight"]
        fig = px.pie(alloc, names="Asset", values="Weight", hole=0.45, title="Portfolio Allocation")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Allocation Summary")
        st.dataframe(alloc.assign(Weight=lambda d: d["Weight"].map(lambda x: f"{x:.2%}")), width="stretch")

with tabs[1]:
    st.subheader("Dataset Overview")
    st.dataframe(diagnostics, width="stretch")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Assets", len(assets))
    c2.metric("Observations", f"{len(prices):,}")
    c3.metric("Missing Values", int(prices.isna().sum().sum()))
    c4.metric("Duplicate Dates", int(prices.index.duplicated().sum()))
    st.plotly_chart(px.line(prices, title="Price History"), width="stretch")
    st.plotly_chart(px.line(returns, title="Daily Returns"), width="stretch")
    st.dataframe(prices.describe().T, width="stretch")

with tabs[2]:
    st.subheader("Return Analysis")
    monthly = (1 + returns).resample("ME").prod() - 1
    annual = (1 + returns).resample("YE").prod() - 1
    cumulative = (1 + port_returns).cumprod() - 1
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily Mean Return", pct(port_returns.mean()))
    c2.metric("Monthly Mean Return", pct(((1 + port_returns).resample("ME").prod() - 1).mean()))
    c3.metric("Compound Growth", pct(growth.iloc[-1] / initial_value - 1))
    st.plotly_chart(px.line(growth, title="Portfolio Growth Curve"), width="stretch")
    st.plotly_chart(px.line(cumulative, title="Cumulative Portfolio Return"), width="stretch")
    st.plotly_chart(px.histogram(port_returns, nbins=60, title="Return Distribution"), width="stretch")
    st.write("Monthly Returns")
    st.dataframe(monthly.tail(12).style.format("{:.2%}"), width="stretch")
    st.write("Annual Returns")
    st.dataframe(annual.style.format("{:.2%}"), width="stretch")

with tabs[3]:
    st.subheader("Risk Analysis")
    corr = returns.corr()
    cov = returns.cov() * TRADING_DAYS
    asset_vol = returns.std() * np.sqrt(TRADING_DAYS)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Variance", f"{metrics['variance']:.6f}")
    c2.metric("Annual Volatility", pct(metrics["annual_volatility"]))
    c3.metric("Maximum Drawdown", pct(metrics["max_drawdown"]))
    c4.metric("Sortino Ratio", f"{metrics['sortino']:.2f}")
    st.plotly_chart(px.imshow(corr, text_auto=".2f", title="Correlation Heatmap", color_continuous_scale="RdBu_r"), width="stretch")
    st.plotly_chart(px.line(metrics["drawdown"], title="Drawdown Plot"), width="stretch")
    vol_df = asset_vol.reset_index()
    vol_df.columns = ["Asset", "Annualized Volatility"]
    st.plotly_chart(px.bar(vol_df, x="Asset", y="Annualized Volatility", title="Volatility Comparison"), width="stretch")
    st.write("Annualized Covariance Matrix")
    st.dataframe(cov.style.format("{:.5f}"), width="stretch")

with tabs[4]:
    st.subheader("Value at Risk")
    daily = pd.DataFrame(
        [
            ["Historical VaR", hist_var, hist_var * np.sqrt(5), hist_var * np.sqrt(21)],
            ["Parametric VaR", param_var, param_var * np.sqrt(5), param_var * np.sqrt(21)],
            ["Expected Shortfall", cvar, cvar * np.sqrt(5), cvar * np.sqrt(21)],
        ],
        columns=["Method", "Daily", "Weekly", "Monthly"],
    )
    st.dataframe(daily.style.format({"Daily": "{:.2%}", "Weekly": "{:.2%}", "Monthly": "{:.2%}"}), width="stretch")
    st.markdown(
        f"<div class='ql-warning'>At {confidence:.0%} confidence, the model estimates a one-day portfolio loss worse than {pct(hist_var)} should be unusual under historical conditions. Expected shortfall estimates the average loss in that tail at {pct(cvar)}.</div>",
        unsafe_allow_html=True,
    )
    st.plotly_chart(px.histogram(port_returns, nbins=70, title="Portfolio Return Distribution with VaR"), width="stretch")

with tabs[5]:
    st.subheader("Portfolio Optimization")
    asset_points = asset_risk_return(returns)
    curve = frontier_curve(frontier)
    fig = px.scatter(
        frontier,
        x="volatility",
        y="return",
        color="sharpe",
        color_continuous_scale="Viridis",
        title="Efficient Frontier Simulation",
        labels={"volatility": "Annualized Risk", "return": "Annualized Return", "sharpe": "Sharpe"},
    )
    fig.add_trace(
        go.Scatter(
            x=curve["volatility"],
            y=curve["return"],
            mode="lines",
            line=dict(width=4, color="#111827"),
            name="Efficient Frontier",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=asset_points["volatility"],
            y=asset_points["return"],
            mode="markers+text",
            text=asset_points["Asset"],
            textposition="top center",
            marker=dict(size=13, color="#f97316", line=dict(width=1, color="#7c2d12")),
            name="Individual Assets",
        )
    )
    fig.add_trace(go.Scatter(x=[max_sharpe["volatility"]], y=[max_sharpe["return"]], mode="markers", marker=dict(size=16, color="red", symbol="star"), name="Maximum Sharpe Portfolio"))
    fig.add_trace(go.Scatter(x=[min_variance["volatility"]], y=[min_variance["return"]], mode="markers", marker=dict(size=16, color="blue", symbol="diamond"), name="Minimum Variance Portfolio"))
    st.plotly_chart(fig, width="stretch")

    opt = pd.DataFrame(
        {
            "Current": weights,
            "Max Sharpe": max_sharpe[assets].astype(float),
            "Min Variance": min_variance[assets].astype(float),
        }
    )
    st.dataframe(opt.style.format("{:.2%}"), width="stretch")

with tabs[6]:
    st.subheader("Portfolio Comparison")
    display_comparison = comparison.copy()
    display_comparison["Ending Value"] = display_comparison["Ending Value"].map(money)
    for col in ["Annual Return", "Annual Volatility", "Max Drawdown"]:
        display_comparison[col] = display_comparison[col].map(pct)
    for col in ["Sharpe Ratio", "Sortino Ratio"]:
        display_comparison[col] = display_comparison[col].map(lambda x: f"{x:.2f}")
    st.dataframe(display_comparison, width="stretch")

    comparison_fig = go.Figure()
    comparison_fig.add_trace(go.Bar(name="Annual Return", x=comparison["Portfolio"], y=comparison["Annual Return"]))
    comparison_fig.add_trace(go.Bar(name="Annual Volatility", x=comparison["Portfolio"], y=comparison["Annual Volatility"]))
    comparison_fig.update_layout(
        title="Return vs Risk by Portfolio",
        barmode="group",
        yaxis_tickformat=".0%",
        xaxis_title="",
        yaxis_title="Annualized Rate",
    )
    st.plotly_chart(comparison_fig, width="stretch")

    best_sharpe = comparison.loc[comparison["Sharpe Ratio"].idxmax(), "Portfolio"]
    lowest_risk = comparison.loc[comparison["Annual Volatility"].idxmin(), "Portfolio"]
    st.markdown(
        f"<div class='ql-note'>Best risk-adjusted result: <strong>{best_sharpe}</strong>. Lowest volatility: <strong>{lowest_risk}</strong>.</div>",
        unsafe_allow_html=True,
    )

with tabs[7]:
    st.subheader("Scenario Analysis")
    st.markdown(
        "<div class='ql-note'>Stress-test the current allocation by applying hypothetical price shocks to selected assets.</div>",
        unsafe_allow_html=True,
    )
    scenario_asset = st.selectbox("Single-asset shock target", assets, index=int(np.argmax(weights.values)))
    shock_pct = st.slider("Single-asset shock", -60, 30, -20, 5) / 100
    custom_scenarios = [
        (f"{scenario_asset} moves {shock_pct:.0%}", {scenario_asset: shock_pct}),
        *default_shocks[1:],
    ]
    scenario_table = scenario_results(weights, initial_value, custom_scenarios)
    display_scenarios = scenario_table.copy()
    display_scenarios["Portfolio Impact"] = display_scenarios["Portfolio Impact"].map(pct)
    display_scenarios["Estimated Value"] = display_scenarios["Estimated Value"].map(money)
    display_scenarios["Estimated P/L"] = display_scenarios["Estimated P/L"].map(money)
    st.dataframe(display_scenarios, width="stretch")

    scenario_fig = px.bar(
        scenario_table,
        x="Scenario",
        y="Portfolio Impact",
        title="Estimated Portfolio Impact by Scenario",
        labels={"Portfolio Impact": "Estimated Portfolio Impact"},
    )
    scenario_fig.update_layout(yaxis_tickformat=".0%")
    st.plotly_chart(scenario_fig, width="stretch")

with tabs[8]:
    st.subheader("Monte Carlo Simulation")
    sims = monte_carlo(port_returns, initial_value, mc_days, mc_paths)
    path_fig = go.Figure()
    for col in sims.iloc[:, : min(80, sims.shape[1])].columns:
        path_fig.add_trace(go.Scatter(y=sims[col], mode="lines", line=dict(width=1), opacity=0.25, showlegend=False))
    path_fig.update_layout(title="Simulated Future Portfolio Paths", xaxis_title="Trading Days", yaxis_title="Portfolio Value")
    st.plotly_chart(path_fig, width="stretch")

    final_values = sims.iloc[-1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Expected Future Wealth", money(final_values.mean()))
    c2.metric("Probability of Loss", pct((final_values < initial_value).mean()))
    c3.metric("5th Percentile", money(final_values.quantile(0.05)))
    c4.metric("95th Percentile", money(final_values.quantile(0.95)))
    st.plotly_chart(px.histogram(final_values, nbins=60, title="Future Value Distribution"), width="stretch")

with tabs[9]:
    st.subheader("Automated Insights")
    insights = insight_text(metrics, weights, returns, returns.corr(), var_95, cvar_95)
    for item in insights:
        st.markdown(f"<div class='ql-note'>{item}</div>", unsafe_allow_html=True)
        st.write("")
    st.write("Performance Metrics")
    metric_table = pd.DataFrame(
        {
            "Metric": ["Sharpe Ratio", "Sortino Ratio", "Calmar Ratio", "Annual Return", "Annual Volatility", "Maximum Drawdown"],
            "Value": [
                f"{metrics['sharpe']:.2f}",
                f"{metrics['sortino']:.2f}",
                f"{metrics['calmar']:.2f}",
                pct(metrics["annual_return"]),
                pct(metrics["annual_volatility"]),
                pct(metrics["max_drawdown"]),
            ],
        }
    )
    st.dataframe(metric_table, width="stretch")

with tabs[10]:
    st.subheader("Report Generator")
    insights = insight_text(metrics, weights, returns, returns.corr(), var_95, cvar_95)
    report_comparison = display_comparison if "display_comparison" in locals() else comparison.copy()
    if "display_comparison" not in locals():
        report_comparison["Ending Value"] = report_comparison["Ending Value"].map(money)
        for col in ["Annual Return", "Annual Volatility", "Max Drawdown"]:
            report_comparison[col] = report_comparison[col].map(pct)
        for col in ["Sharpe Ratio", "Sortino Ratio"]:
            report_comparison[col] = report_comparison[col].map(lambda x: f"{x:.2f}")
    report_scenarios = scenario_table.copy()
    report_scenarios["Portfolio Impact"] = report_scenarios["Portfolio Impact"].map(pct)
    report_scenarios["Estimated Value"] = report_scenarios["Estimated Value"].map(money)
    report_scenarios["Estimated P/L"] = report_scenarios["Estimated P/L"].map(money)
    report_html = html_report(prices, weights, metrics, daily, insights, report_comparison, report_scenarios)
    b64 = base64.b64encode(report_html.encode("utf-8")).decode("utf-8")
    st.download_button("Download HTML Report", report_html, file_name="quantlab_portfolio_report.html", mime="text/html")
    st.markdown(
        f"<a href='data:text/html;base64,{b64}' target='_blank'>Open report in a new browser tab</a>",
        unsafe_allow_html=True,
    )
    st.info("PDF export can be produced by opening the HTML report and using your browser's Print to PDF option.")
