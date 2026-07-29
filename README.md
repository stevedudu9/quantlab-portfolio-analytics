# QuantLab — Portfolio Analytics

[![Live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://quantlab-portfolio-analytics.streamlit.app/) [![Repository](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/stevedudu9/quantlab-portfolio-analytics) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

QuantLab is an interactive portfolio analytics application for exploring portfolio performance, risk, allocation, efficient frontiers, and scenario analysis.

## Screenshots

![QuantLab dashboard](media/quantlab_demo.gif)

## Features

- Portfolio performance and risk metrics
- Allocation comparison and efficient-frontier analysis
- Scenario analysis and downloadable reporting
- Interactive Streamlit workflow designed for exploratory use

## Technology stack

Python, Streamlit, pandas, NumPy, Plotly, and portfolio-analytics libraries.

## Installation

```bash
git clone https://github.com/stevedudu9/quantlab-portfolio-analytics.git
cd quantlab-portfolio-analytics
python -m pip install -r requirements.txt
```

## Running locally

```bash
streamlit run app.py
```

## Project structure

```text
app.py            Streamlit application
data/             Example and supporting data
media/            README media assets
screenshots/      Product screenshots
docs/             Supporting documentation
requirements.txt  Python dependencies
```

## Methodology

The application transforms portfolio inputs into return, volatility, allocation, and scenario views. It is intended to make the assumptions and trade-offs behind portfolio analytics easier to inspect.

## Validation and testing

Inputs and calculations should be checked against known sample portfolios before relying on results. The application is designed for analysis and demonstration, not execution.

## Limitations

Outputs depend on the data supplied and the assumptions selected. Historical analysis does not predict future returns and is not investment advice.

## Future improvements

- Expand automated calculation checks and representative test fixtures.
- Add clearer in-app provenance for each input dataset.

## License

Distributed under the [MIT License](LICENSE).

---

Built by [Steve Dudu](https://github.com/stevedudu9) · [Portfolio](https://github.com/stevedudu9/data-portfolio)
