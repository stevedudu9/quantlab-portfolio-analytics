# Building QuantLab: Portfolio Analytics, Risk, Optimization, and Simulation in Python

QuantLab is an interactive financial analytics dashboard built to demonstrate how statistical methods can support portfolio analysis and risk management. The project combines data cleaning, return analysis, portfolio theory, Value at Risk, optimization, scenario testing, Monte Carlo simulation, visualization, and automated reporting.

## Problem

Investors and analysts often need to answer practical questions:

- How has a portfolio performed?
- How risky is it?
- Which assets contribute most to volatility?
- What allocation produces better risk-adjusted performance?
- What happens under adverse scenarios?
- What is the range of possible future outcomes?

QuantLab answers these questions through a single Streamlit application.

## Data Input

The dashboard accepts either:

- A wide CSV with `Date` and one price column per asset
- Multiple OHLC files with `Date` and `Close` or `Adjusted Close`

After loading the data, the app sorts dates, converts numeric fields, handles missing values, removes duplicate asset columns, and computes daily percentage returns.

## Return Analysis

Daily returns are calculated as:

```text
return_t = price_t / price_(t-1) - 1
```

Portfolio returns are the weighted sum of asset returns:

```text
portfolio_return_t = sum(weight_i * return_i,t)
```

The dashboard then calculates cumulative growth:

```text
portfolio_value_t = initial_value * product(1 + portfolio_return_t)
```

This supports metrics such as total return, annualized return, monthly return, annual return, and compound growth.

## Risk Analysis

QuantLab calculates volatility, variance, covariance, correlation, and maximum drawdown.

Annualized volatility is calculated as:

```text
annualized_volatility = daily_standard_deviation * sqrt(252)
```

The covariance matrix measures how asset returns move together. The correlation matrix normalizes covariance so relationships are easier to interpret on a scale from -1 to +1.

Maximum drawdown measures the worst observed decline from a previous portfolio peak:

```text
drawdown_t = portfolio_value_t / running_max_t - 1
```

## Value at Risk and Expected Shortfall

Value at Risk estimates how much the portfolio could lose over a time horizon at a selected confidence level.

Historical VaR uses the empirical return distribution:

```text
VaR = -quantile(portfolio_returns, 1 - confidence)
```

Parametric VaR assumes returns are approximately normally distributed:

```text
VaR = -(mean_return - z_score * standard_deviation)
```

Expected Shortfall, also called CVaR, estimates the average loss beyond the VaR threshold:

```text
CVaR = -mean(returns below VaR threshold)
```

This is useful because VaR shows a cutoff, while CVaR gives information about the severity of tail losses.

## Portfolio Optimization

QuantLab uses Modern Portfolio Theory concepts to compare possible allocations.

The app simulates thousands of random portfolios. For each portfolio, it calculates:

- Expected annual return
- Annualized volatility
- Sharpe ratio

The Sharpe ratio measures return per unit of risk:

```text
Sharpe Ratio = (annual_return - risk_free_rate) / annualized_volatility
```

The dashboard highlights:

- Maximum Sharpe portfolio
- Minimum variance portfolio
- Efficient frontier
- Individual asset risk-return points

This helps users compare the current allocation with optimized alternatives.

## Scenario Analysis

Scenario analysis asks practical "what if" questions.

For example, if Apple is 20 percent of the portfolio and Apple falls 20 percent, then the portfolio impact is:

```text
0.20 * -0.20 = -0.04
```

So the estimated portfolio impact is -4 percent.

This weight-based approach correctly reflects portfolio exposure instead of being distorted by the absolute stock price level.

## Monte Carlo Simulation

Monte Carlo simulation generates thousands of possible future paths using the historical portfolio return mean and volatility.

Each simulated path evolves as:

```text
future_value_t = initial_value * product(1 + simulated_return_t)
```

The final distribution is used to estimate:

- Expected future wealth
- Probability of loss
- 5th percentile outcome
- 95th percentile outcome

This gives users a probabilistic view of future outcomes rather than a single-point forecast.

## Automated Insights and Reporting

QuantLab converts model outputs into plain-language insights. The report generator exports an HTML report containing:

- Executive summary
- Portfolio allocation
- Portfolio comparison
- Scenario analysis
- Value at Risk
- Automated insights
- Dataset summary

## Validation

The app was tested to ensure:

- Portfolio calculations execute successfully
- Optimization routines complete without errors
- Scenario analysis correctly incorporates portfolio weights
- Monte Carlo simulations execute successfully
- CSV upload handling supports common formats
- Streamlit interface loads without runtime exceptions
- Sample datasets reproduce consistent analytical results

## Conclusion

QuantLab demonstrates how statistical programming can turn raw price data into portfolio intelligence. It combines financial mathematics, risk modeling, optimization, simulation, visualization, and communication into one end-to-end analytics project.
