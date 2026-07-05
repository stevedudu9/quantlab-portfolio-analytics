# QuantLab - Financial Risk & Portfolio Analytics

QuantLab is an interactive Streamlit platform for portfolio analytics, financial risk measurement, optimization, Monte Carlo simulation, scenario analysis, and professional investment reporting.

It is designed as a portfolio-quality data analytics project for finance, statistics, quantitative analysis, and risk-management roles.

## Live Demo

[Open QuantLab on Streamlit](https://quantlab-portfolio-analytics.streamlit.app/)

## Features

- Portfolio builder with equal-weight and custom-weight allocation
- CSV upload for wide price files or multiple OHLC asset files
- Dataset diagnostics for missing values, duplicate dates, and summary statistics
- Return analysis for daily, monthly, annual, cumulative, and compound returns
- Risk analytics for volatility, variance, covariance, correlation, and maximum drawdown
- Value at Risk with historical VaR, parametric VaR, and expected shortfall
- Efficient frontier visualization with random portfolios, individual assets, maximum Sharpe portfolio, and minimum variance portfolio
- Portfolio comparison across current/user, equal-weight, maximum Sharpe, and minimum variance portfolios
- Scenario analysis for asset shocks, technology drawdowns, and broad rate-sensitive market repricing
- Monte Carlo simulation for future wealth distributions and probability of loss
- Automated natural-language insights
- Downloadable HTML report with executive summary, allocation, comparison, scenario analysis, VaR, and insights

## Workflow

```mermaid
flowchart LR
    A["Upload CSV or Use Sample Data"] --> B["Build Portfolio"]
    B --> C["Analyze Returns"]
    C --> D["Measure Risk and VaR"]
    D --> E["Optimize Allocation"]
    E --> F["Compare Portfolios"]
    F --> G["Run Scenarios and Monte Carlo"]
    G --> H["Generate Report"]
```

## Screenshots

Animated demo:

![QuantLab demo](media/quantlab_demo.gif)

Portfolio overview:

![Portfolio overview](screenshots/portfolio.png)

Efficient frontier:

![Efficient frontier](screenshots/efficient-frontier.png)

Portfolio comparison:

![Portfolio comparison](screenshots/comparison.png)

Scenario analysis:

![Scenario analysis](screenshots/scenario-analysis.png)

Report generator:

![Report generator](screenshots/report.png)

## Installation

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Example Dataset

The app includes:

```text
data/sample_prices.csv
```

Sample assets:

- AAPL
- MSFT
- NVDA
- TSLA
- SPY

## CSV Formats

QuantLab accepts either format.

Wide format:

```text
Date,AAPL,MSFT,NVDA,TSLA,SPY
2023-01-03,100,100,100,100,100
```

Multiple OHLC files:

```text
Date,Open,High,Low,Close,Adjusted Close,Volume
2023-01-03,125,130,124,128,128,50000000
```

## Report Output

The report generator creates a downloadable HTML file containing:

- Executive Summary
- Portfolio Allocation
- Portfolio Comparison
- Scenario Analysis
- Value at Risk
- Automated Insights
- Dataset Summary

The HTML report can be printed to PDF from the browser.

## Portfolio Materials

- [Deployment Guide](DEPLOYMENT.md)
- [Demo Video Script](docs/demo_video_script.md)
- [Technical Blog Post](docs/technical_blog_post.md)
- [Interview Practice Guide](docs/interview_prep.md)
- [Final Portfolio Summary](docs/final_portfolio_summary.md)

## Validation

QuantLab was tested to ensure:

- Portfolio calculations execute successfully
- Optimization routines complete without errors
- Scenario analysis correctly incorporates portfolio weights
- Monte Carlo simulations execute successfully
- CSV uploads handle common formatting issues
- Streamlit interface loads without runtime exceptions
- Sample datasets reproduce consistent analytical results

## Future Enhancements

- Live market data integration
- Benchmark-relative analytics
- Factor exposure analysis
- Black-Litterman optimization
- Stress testing with macroeconomic assumptions
- Sector and asset-class tagging
- PDF report generation directly from the app
- Authentication and saved user portfolios

## Disclaimer

QuantLab is an analytics and education project. It does not provide financial advice, and model outputs should be reviewed before being used in real investment decisions.
