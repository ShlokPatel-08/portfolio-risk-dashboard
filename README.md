# Portfolio Risk Dashboard & PepsiCo DCF Valuation

An interactive finance project combining portfolio risk analysis in Python with a PepsiCo discounted cash flow model in Excel. Compare a stock portfolio with SPY, explore simulated market shocks, and examine how operating assumptions affect company valuation.

**[Open dashboard](https://shlokpatel-08-portfolio-risk-dashboard-app-on30c0.streamlit.app/) · [Excel valuation workbook](PepsiCo_DCF.xlsx)**

## Features

| Module | Analysis |
| --- | --- |
| **Performance** | Compare portfolio and SPY growth over a rolling five-year history, including annualized return, volatility, and maximum drawdown. |
| **Risk & Stress** | Estimate portfolio beta and examine the effect of a hypothetical SPY move between −20% and +20%. |
| **Simulation** | Generate **1,000 one-year scenarios**, each using **252 sampled trading days**, and compare baseline and stressed ending values, loss frequencies, and percentiles. |
| **Allocation Lab** | Compare equal starting weights with custom allocations and examine each stock's contribution to portfolio variance. |
| **PepsiCo Valuation** | Review a **five-year Excel DCF**, Bear/Base/Bull assumptions, a WACC estimate, and valuation sensitivities. View saved valuation results and download the workbook. |

## Methods

### Portfolio analysis

Select four or five stocks from **AAPL, MSFT, JPM, JNJ, and XOM**, with **SPY** as the market benchmark. Adjusted daily prices are retrieved through `yfinance` and cached for one hour.

Portfolios follow a buy-and-hold approach: capital is allocated at the start, and weights drift with prices. Allocation Lab compares this approach under equal and custom starting weights.

- **Annualized return:** compound growth over the observed calendar period.
- **Annualized volatility:** standard deviation of daily returns multiplied by √252.
- **Maximum drawdown:** largest decline from a previous portfolio value peak.
- **Beta:** covariance of portfolio and SPY returns divided by SPY return variance.
- **Risk contribution:** each stock's share of portfolio variance, using starting weights and the historical covariance matrix.

### Simulation and stress testing

The simulation uses a **historical bootstrap**. It samples complete daily return rows with replacement, so all stocks experience the same sampled days and retain their observed same-day relationships. Fixed seeds make results reproducible for a given dataset.

Simulations start from the holdings at the end of the historical period. The displayed probability of loss is the fraction of simulated ending balances below that starting value. A one-time, beta-based market shock is applied to the baseline outcomes to create the stressed comparison.

A historical holdout check uses returns available before its cutoff to generate scenarios, then compares their percentiles with the actual result over the following 252 trading days.

### PepsiCo valuation

The Excel model combines **FY2023–FY2025 historical financials** with **FY2026–FY2030 forecasts**. It includes:

- Revenue, operating profit, tax, depreciation, capital expenditure, and working capital forecasts.
- Free cash flow to the firm, terminal value, and an enterprise-to-equity value bridge.
- A CAPM cost of equity, a historical borrowing-cost proxy, and a WACC estimate.
- Bear, Base, and Bull assumptions for revenue growth and operating margin.
- Value-per-share sensitivities to discount rates and terminal growth.

The included model uses an **assumed 8% DCF discount rate** and **2.5% terminal growth**; the calculated WACC is shown separately for comparison. Financial statement amounts are in **USD millions**, and per-share values are in **USD**. Sources, dates, and forecast assumptions are documented in the workbook.

The dashboard displays Excel's **saved formula results**. Scenario selection and recalculation take place in Excel.

## Technology

**Python · Streamlit · pandas · Altair · yfinance · openpyxl · Microsoft Excel**

## Run locally

Python **3.14** was used for local development. With a Python environment active, run:

```bash
git clone https://github.com/ShlokPatel-08/portfolio-risk-dashboard.git
cd portfolio-risk-dashboard
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```

Open [http://localhost:8503](http://localhost:8503). Keep the terminal running while using the local app. Market data retrieval requires an internet connection; Excel is needed to edit and recalculate the valuation workbook.

## Project files

| File | Purpose |
| --- | --- |
| [app.py](app.py) | Dashboard, portfolio calculations, simulations, and Excel result reader. |
| [PepsiCo_DCF.xlsx](PepsiCo_DCF.xlsx) | DCF, WACC, historical beta, scenarios, and sensitivity analysis. |
| [Export_Beta_Prices.py](Export_Beta_Prices.py) | Export script for PepsiCo and SPY adjusted monthly price observations. |
| [pepsico_beta_prices.csv](pepsico_beta_prices.csv) | Historical prices supporting the Excel beta calculation. |
| [requirements.txt](requirements.txt) | Pinned Python package versions. |
| [.gitignore](.gitignore) | Exclusions for environments, caches, credentials files, and temporary files. |

## Update the Excel valuation

1. Open the project's `PepsiCo_DCF.xlsx` in Excel. Change `Scenarios!B7` or other model inputs, recalculate, and save.
2. For the **local dashboard**, refresh the page after saving.
3. For the **hosted dashboard**, commit and push the saved workbook to the repository's `main` branch, then refresh after Streamlit has synchronized the update.

Downloaded workbooks are independent copies. Editing a download leaves the repository's workbook and hosted results unchanged.

## Scope and limitations

This project uses historical data and illustrative valuation assumptions. The portfolio's rolling price history is separate from the Excel model's FY2025 financial basis.

Bootstrap scenarios depend on the selected sample, do not preserve the original order of trading days, and cannot represent return observations absent from that sample. The beta shock is a simplified linear estimate, and the holdout check covers one historical period. Portfolio calculations exclude transaction fees and taxes.

DCF results depend on growth, margins, reinvestment, discount rates, and terminal assumptions. The hypothetical purchase price is a model input rather than a live market quote.
