# Portfolio Risk Dashboard & PepsiCo Valuation

A Python and Excel finance project combining historical portfolio analysis, market stress testing, bootstrap simulations, and a five-year PepsiCo discounted cash flow valuation.

[Dashboard](https://shlokpatel-08-portfolio-risk-dashboard-app-on30c0.streamlit.app/) | [Excel valuation model](PepsiCo_DCF.xlsx)

## Overview

The project examines how stock selection, starting allocations, and market shocks affect portfolio outcomes. It also connects an Excel valuation model to Streamlit, displaying the workbook's saved scenario and valuation results alongside a downloadable model.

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

Portfolios follow a buy-and-hold approach, allowing weights to drift as prices change. Volatility is annualized using 252 trading days. Beta is calculated as portfolio–SPY return covariance divided by SPY return variance. Risk contributions use starting weights and the historical covariance matrix.

### Simulation

Each simulated year samples 252 historical daily return rows with replacement. Stocks share the same sampled days, preserving their observed same-day relationships. Fixed random seeds support reproducibility.

Simulations begin with the holdings at the end of the historical period. Loss frequency measures outcomes below that starting value. A one-time beta-based shock creates the stressed comparison. A historical holdout check compares scenarios generated from earlier returns with one subsequent historical period.

### PepsiCo DCF

The workbook combines FY2023–FY2025 historical financials with FY2026–FY2030 forecasts. It projects free cash flow to the firm, estimates terminal and enterprise values, and bridges enterprise value to equity value per share.

The included model uses an assumed 8% discount rate and 2.5% terminal growth. A calculated WACC is presented separately for comparison. Revenue growth and operating margin vary across Bear, Base, and Bull scenarios.

Financial statement amounts are in USD millions; per-share values are in USD. Sources and forecast assumptions are documented in the workbook.

## Technology

Python · Streamlit · pandas · Altair · yfinance · openpyxl · Microsoft Excel

## Run locally

Python 3.14 was used for local development. From the project directory, with a Python environment active:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```

Local address: [http://localhost:8503](http://localhost:8503).

## Valuation updates

The dashboard reads Excel's saved formula results. Update assumptions in `PepsiCo_DCF.xlsx`, recalculate, and save the workbook. Local results update on refresh. Hosted updates require committing and pushing the saved workbook to GitHub, followed by a refresh after deployment synchronization.

Downloaded workbooks are independent copies and do not modify the hosted model.

## Model Design and Interpretation

The project emphasizes transparent calculations, reproducible analysis, and clearly documented assumptions. Users can trace portfolio risk back to individual holdings and follow operating forecasts through to estimated equity value per share.

Historical bootstrap simulations explore return patterns represented in the selected sample, while linear beta-based shocks provide a consistent way to compare market stress scenarios. A holdout check adds a comparison with one subsequent historical period. Portfolio results are measured before transaction fees and taxes.

The Excel DCF makes the relationship between business assumptions and valuation explicit. Scenario and sensitivity analysis show how growth, margins, reinvestment, discount rates, and terminal assumptions influence estimated value. A hypothetical purchase-price input supports comparison across valuation scenarios.
