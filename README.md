# Portfolio Risk Dashboard & PepsiCo Valuation

A Python and Excel finance project combining historical portfolio analysis, market stress testing, bootstrap simulations, and a five-year PepsiCo discounted cash flow valuation.

[Live Demo](https://shlokpatel-08-portfolio-risk-dashboard-app-on30c0.streamlit.app/) | [Download Excel model](https://raw.githubusercontent.com/ShlokPatel-08/portfolio-risk-dashboard/main/PepsiCo_DCF.xlsx)

## Overview

The project examines how stock selection, starting allocations, and market shocks affect portfolio outcomes. It also connects an Excel valuation model to Streamlit, displaying the workbook's saved scenario and valuation results alongside a downloadable model.

## Preview

### Portfolio performance

![Portfolio performance compared with SPY, including ending value and total returns](assets/screenshots/performance.png)

### PepsiCo valuation

![Saved Base scenario showing estimated value per share, hypothetical purchase price, and implied downside](assets/screenshots/pepsico-valuation.png)

Screenshots show example runs; results depend on the selected inputs and data.

## Features

| Module | Capabilities |
| --- | --- |
| Performance | Five-year portfolio comparison against SPY, annualized return, volatility, and maximum drawdown. |
| Risk & Stress | Historical beta estimation and hypothetical SPY shocks ranging from −20% to +20%. |
| Simulation | 1,000 one-year bootstrap scenarios, baseline and stressed distributions, loss frequencies, and outcome percentiles. |
| Allocation Lab | Equal versus custom starting weights and individual contributions to portfolio variance. |
| PepsiCo Valuation | DCF workbook, WACC estimate, Bear/Base/Bull scenarios, valuation sensitivities, and saved results displayed in the app. |

## Methodology

### Portfolio analysis

The app uses adjusted daily prices from Yahoo Finance through `yfinance`. Users select four or five stocks from AAPL, MSFT, JPM, JNJ, and XOM, with SPY as the benchmark.

Portfolios follow a buy-and-hold approach, allowing weights to drift as prices change. Volatility is annualized using 252 trading days. Beta is calculated as portfolio–SPY return covariance divided by SPY return variance. Risk contributions use starting weights and the historical covariance matrix. Portfolio results are measured before transaction fees and taxes.

### Simulation

Each simulated year samples 252 historical daily return rows with replacement. Stocks share the same sampled days, preserving their observed same-day relationships. Fixed random seeds support reproducibility.

Simulations begin with the holdings at the end of the historical period. Loss frequency measures outcomes below that starting value. A one-time beta-based shock creates the stressed comparison. A historical holdout check compares scenarios generated from earlier returns with one subsequent historical period.

### PepsiCo DCF

The workbook combines FY2023–FY2025 historical financials with FY2026–FY2030 forecasts. It projects free cash flow to the firm, estimates terminal and enterprise values, and bridges enterprise value to equity value per share.

The included model uses an assumed 8% discount rate and 2.5% terminal growth. A calculated WACC is presented separately for comparison. Revenue growth and operating margin vary across Bear, Base, and Bull scenarios.

Financial statement amounts are in USD millions; per-share values are in USD. Sources and forecast assumptions are documented in the workbook.

## Technology

Python · Streamlit · pandas · Altair · yfinance · openpyxl · Microsoft Excel

## “Developer setup (optional)”

**Prerequisites**

- Python 3.14, the version used for local development.
- Git and an internet connection for market data retrieval.
- Microsoft Excel to edit and recalculate the valuation workbook.

With a Python environment active:

```bash
git clone https://github.com/ShlokPatel-08/portfolio-risk-dashboard.git
cd portfolio-risk-dashboard
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```

For local development, run the commands above, then enter `localhost:8503` in your browser. To use the online dashboard, click **Live Demo** at the top of this README.

## Valuation updates

The dashboard reads Excel's saved formula results. Update assumptions in `PepsiCo_DCF.xlsx`, recalculate, and save the workbook. Local results update on refresh. Hosted updates require committing and pushing the saved workbook to GitHub, followed by a refresh after deployment synchronization.

Downloaded workbooks are independent copies and do not modify the hosted model.

## Model Design

- **Reproducibility:** documented inputs and fixed simulation seeds make the analysis repeatable for a given dataset and set of inputs.
- **Scenario analysis:** historical return sampling, linear beta-based shocks, and one historical holdout comparison support exploration of portfolio outcomes.
- **Valuation transparency:** the DCF connects operating assumptions to estimated equity value through forecasts, scenarios, and sensitivity analysis.
