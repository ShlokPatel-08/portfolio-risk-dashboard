# Portfolio Risk Dashboard

A Python and Streamlit project combining historical portfolio analysis, market stress testing, bootstrap simulations, allocation comparisons, and an Excel PepsiCo discounted cash flow valuation.

## Features

| Tab | What it shows |
| --- | --- |
| Performance | Portfolio value versus SPY, annualized returns, volatility, and maximum drawdown. |
| Risk & Stress | Drawdown history, portfolio beta, and the estimated effect of a hypothetical SPY move. |
| Simulation | 1,000 simulated one-year outcomes, baseline and stressed distributions, and a historical holdout check. |
| Allocation Lab | Equal weight versus custom starting allocations, including each stock's contribution to portfolio variance. |
| PepsiCo Valuation | The Excel workbook's saved scenario, estimated value per share, hypothetical purchase price, implied upside or downside, and a workbook download. |

## Run locally

Keep these files in the same project folder:

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit application. |
| `requirements.txt` | Python packages and versions. |
| `PepsiCo_DCF.xlsx` | Excel valuation model and saved results. |
| `README.md` | Project documentation. |

With a Python virtual environment active, run these commands from that folder:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```

Open [http://localhost:8503](http://localhost:8503). Keep the terminal running while using the app. An internet connection is needed to retrieve portfolio market data.

## Portfolio methods

- Select four or five stocks from AAPL, MSFT, JPM, JNJ, and XOM. SPY is the benchmark.
- The app retrieves a rolling five years of adjusted daily prices through `yfinance` and caches the downloaded data for one hour.
- Portfolios start with equal dollar allocations and follow a buy-and-hold approach. Weights drift as prices change. Allocation Lab also supports custom starting weights totaling 100%.
- Volatility is annualized using 252 trading days. Beta is the covariance of portfolio and SPY returns divided by SPY return variance.
- Simulations sample 252 historical daily return rows with replacement. Each sampled row contains all selected stocks, preserving their observed same-day relationships. Seeds are fixed for reproducibility.
- Simulations begin with holdings at the end of the historical period. The reported loss frequency compares simulated ending balances with that starting balance.
- The stress comparison applies one beta-based shock to the simulated outcomes. The historical holdout check uses returns available before its cutoff to compare simulations with one subsequent historical period.
- Risk contributions use starting weights and historical return covariances; they are contributions to portfolio variance.

## PepsiCo Excel model

The workbook uses an FY2025 financial basis and forecasts FY2026 through FY2030. It includes four sheets:

- **Sheet1:** operating forecasts, free cash flow, discounted cash flow valuation, terminal value, equity value, and sensitivities.
- **WACC:** cost of equity, historical borrowing cost, capital structure, and a calculated discount-rate comparison.
- **BETA:** PepsiCo and SPY adjusted monthly prices and historical beta.
- **Scenarios:** Bear, Base, and Bull assumptions for revenue growth and operating margin.

The dashboard reads Excel's saved formula results. It does not recalculate the workbook or change scenarios in the browser.

To update the displayed valuation:

1. Open `PepsiCo_DCF.xlsx` from the project folder in Excel.
2. Change the scenario in `Scenarios!B7` or update the model inputs.
3. Recalculate and save the workbook under the same filename.
4. Refresh the dashboard.

Editing a separately downloaded copy does not update the project workbook. For a downloaded copy, select **Enable Editing** if Excel prompts you.

## Data and assumptions

Portfolio prices come from Yahoo Finance through `yfinance`. The Excel workbook documents its financial sources, valuation dates, and assumptions. Its historical financial basis is separate from the dashboard's rolling portfolio price history. The hypothetical purchase price is an illustrative input, not a live stock quote.

Historical sampling cannot generate market conditions absent from the sample and does not preserve the original order of trading days. The beta shock is a simplified linear estimate. Portfolio calculations omit transaction fees and taxes, and the valuation depends on its forecast, discount-rate, and terminal-growth assumptions.
