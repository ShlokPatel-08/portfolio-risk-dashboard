import streamlit as st
import yfinance as yf
import pandas as pd
import altair as alt

from pathlib import Path
from io import BytesIO
from math import isfinite
from zipfile import BadZipFile
from openpyxl import load_workbook

st.set_page_config(page_title="Portfolio Risk Dashboard", layout="wide")

st.title("Portfolio Risk Dashboard")
st.write(
    "Build a hypothetical stock portfolio, compare its historical performance "
    "with SPY, and simulate one-year outcomes with and without a market shock."
)

with st.expander("How the model works"):
    st.write(
        "The historical comparison starts with equal amounts in each selected "
        "stock and compares the portfolio with SPY. Each simulation starts with "
        "the holdings at the end of that period and samples 252 historical trading "
        "days with replacement. All stocks use the same sampled days so their "
        "same-day moves stay together. The stress scenario applies a one-time "
        "portfolio shock based on the selected SPY move and portfolio beta."
    )

performance_tab, risk_tab, simulation_tab, allocation_tab, valuation_tab = st.tabs(
    ["Performance", "Risk & Stress", "Simulation", "Allocation Lab", "PepsiCo Valuation"]
)

with valuation_tab:
    st.subheader("PepsiCo DCF valuation")
    st.write(
        "Explore a five-year cash flow forecast, a WACC estimate, "
        "bear/base/bull scenarios, and valuation sensitivities in Excel."
    )
    st.caption("FY2025 financial basis. USD. Illustrative forecast assumptions.")

    workbook_path = Path(__file__).resolve().parent / "PepsiCo_DCF.xlsx"

    try:
        workbook_bytes = workbook_path.read_bytes()
    except OSError:
        st.warning("The valuation workbook is currently unavailable.")
    else:
        try:
            workbook = load_workbook(
                BytesIO(workbook_bytes),
                data_only=True,
                read_only=True,
            )
            try:
                dcf_sheet = workbook["Sheet1"]
                saved_scenario = workbook["Scenarios"]["B7"].value
                saved_value = dcf_sheet["E39"].value
                saved_purchase = dcf_sheet["E41"].value
                saved_upside = dcf_sheet["E42"].value
            finally:
                workbook.close()
        except (OSError, KeyError, ValueError, BadZipFile):
            st.warning("Saved valuation results could not be read.")
        else:
            figures = (saved_value, saved_purchase, saved_upside)
            valid_figures = all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and isfinite(value)
                for value in figures
            )

            if valid_figures and saved_scenario in ("Bear", "Base", "Bull"):
                st.caption(f"Saved Excel scenario: {saved_scenario}")

                value_col, purchase_col, upside_col = st.columns(3)

                value_col.metric(
                    "Estimated value per share",
                    f"${saved_value:,.2f}",
                )
                purchase_col.metric(
                    "Hypothetical purchase price",
                    f"${saved_purchase:,.2f}",
                )
                upside_col.metric(
                    "Implied upside / downside",
                    f"{saved_upside:+.2%}",
                )
            else:
                st.info(
                    "Recalculate and save the workbook in Excel "
                    "to populate its saved results."
                )

        st.download_button(
            label="Download PepsiCo valuation workbook",
            data=workbook_bytes,
            file_name="PepsiCo_DCF.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="pepsico_workbook_download",
        )
        st.caption(
            "To update these figures, recalculate and save PepsiCo_DCF.xlsx "
            "beside app.py, then refresh this page. When opening a downloaded "
            "copy in Excel, select Enable Editing if prompted."
        )

portfolio_value = st.sidebar.number_input(
    "Starting portfolio value ($)",
    min_value=100,
    value=10000,
    step=100,
)

available_stocks = ["AAPL", "MSFT", "JPM", "JNJ", "XOM"]
selected_stocks = st.sidebar.multiselect(
    "Choose stocks for your portfolio",
    options=available_stocks,
    default=available_stocks,
)
number_of_stocks = len(selected_stocks)

if number_of_stocks < 4:
    st.warning("Please select at least 4 stocks.")
    st.stop()

weight = 1 / number_of_stocks
investment_per_stock = portfolio_value * weight

st.sidebar.subheader("Starting allocation")

for stock in selected_stocks:
    st.sidebar.write(f"{stock}: ${investment_per_stock:,.2f}")

@st.cache_data(ttl=3600)
def load_market_data(tickers):
    return yf.download(
        tickers=tickers,
        period="5y",
        interval="1d",
        auto_adjust=True,
    )


market_data = load_market_data(selected_stocks + ["SPY"])

if market_data is None or market_data.empty or "Close" not in market_data.columns:
    st.error("Yahoo Finance didn't return closing prices.")
    st.stop()

requested_tickers = selected_stocks + ["SPY"]
all_closing_prices = market_data["Close"].reindex(columns=requested_tickers)

missing_tickers = all_closing_prices.columns[all_closing_prices.isna().all()]

if len(missing_tickers) > 0:
    st.error(f"No closing prices received for: {', '.join(missing_tickers)}")
    st.stop()

complete_dates = all_closing_prices.dropna().index

if len(complete_dates) == 0:
    st.error("No trading dates have closing prices for every selected stock and SPY.")
    st.stop()

first_date = complete_dates[0]
last_date = complete_dates[-1]

all_closing_prices = all_closing_prices.loc[first_date:last_date]

    
closing_prices = all_closing_prices[selected_stocks]
benchmark_prices = all_closing_prices["SPY"]


trading_days_per_year = 252

growth_factors = closing_prices / closing_prices.iloc[0]
stock_values = growth_factors * investment_per_stock
portfolio_history = stock_values.sum(axis=1, min_count=number_of_stocks)

ending_value = portfolio_history.iloc[-1]
total_return = ending_value / portfolio_value - 1
portfolio_returns = portfolio_history.pct_change(fill_method=None).dropna()

benchmark_history = benchmark_prices / benchmark_prices.iloc[0] * portfolio_value
comparison = portfolio_history.to_frame(name="Your portfolio")
comparison["SPY"] = benchmark_history

with performance_tab:
    value_column, return_column, spy_column = st.columns(3)
    value_column.metric("Ending portfolio value", f"${ending_value:,.2f}")
    return_column.metric("Portfolio total return", f"{total_return:.2%}")
    spy_return = benchmark_history.iloc[-1] / portfolio_value - 1
    spy_column.metric("SPY total return", f"{spy_return:.2%}")

    st.subheader("Your portfolio vs. SPY")
    st.caption(f"{first_date:%b %d, %Y} to {last_date:%b %d, %Y} · USD")
    st.line_chart(comparison)

    st.subheader("Return and risk comparison")

    # Use the same dates for both investments.
    matched_values = comparison.dropna()
    matched_returns = comparison.pct_change(fill_method=None).dropna()

    years = (matched_values.index[-1] - matched_values.index[0]).days / 365.25

    if years > 0 and len(matched_returns) >= 2:
        growth = matched_values.iloc[-1] / matched_values.iloc[0]
        annualized_returns = growth ** (1 / years) - 1
        annualized_volatility = matched_returns.std() * trading_days_per_year ** 0.5

        drawdowns = matched_values / matched_values.cummax() - 1
        maximum_drawdowns = drawdowns.min()

        comparison_table = pd.DataFrame(
            {
                "Your portfolio": [
                    f"{annualized_returns['Your portfolio']:.2%}",
                    f"{annualized_volatility['Your portfolio']:.2%}",
                    f"{maximum_drawdowns['Your portfolio']:.2%}",
                ],
                "SPY": [
                    f"{annualized_returns['SPY']:.2%}",
                    f"{annualized_volatility['SPY']:.2%}",
                    f"{maximum_drawdowns['SPY']:.2%}",
                ],
            },
            index=["Annualized return", "Annualized volatility", "Maximum drawdown"],
        )

        st.table(comparison_table)
    else:
        st.info("More shared price history is needed to compare return and risk.")

    with st.expander("Inspect the historical data"):
        st.write("Adjusted closing prices", closing_prices.head())
        st.write("Daily portfolio returns", portfolio_returns.head())
        st.write("Investment value by stock", stock_values.head())

paired_returns = comparison.pct_change(fill_method=None).dropna()
portfolio_daily = paired_returns["Your portfolio"]
spy_daily = paired_returns["SPY"]

with risk_tab:
    daily_volatility = portfolio_returns.std()
    annual_volatility = daily_volatility * trading_days_per_year ** 0.5
    drawdown = portfolio_history / portfolio_history.cummax() - 1

    volatility_column, drawdown_column = st.columns(2)
    volatility_column.metric("Annualized volatility", f"{annual_volatility:.2%}")
    drawdown_column.metric("Maximum drawdown", f"{drawdown.min():.2%}")

    st.subheader("Drawdown over time")
    st.line_chart((drawdown * 100).rename("Drawdown (%)"))

    st.subheader("Market stress test")
    if len(paired_returns) < 2:
        st.error("At least two matching daily returns are needed to calculate beta.")
        st.stop()

    spy_variance = spy_daily.var()
    if spy_variance == 0:
        st.error("Beta cannot be calculated because SPY's returns did not vary.")
        st.stop()

    beta = portfolio_daily.cov(spy_daily) / spy_variance
    st.metric("Portfolio beta vs. SPY", f"{beta:.2f}")

    spy_move_percent = st.slider("Hypothetical SPY move (%)", -20, 20, -5)
    estimated_portfolio_move = beta * spy_move_percent / 100
    estimated_dollar_impact = ending_value * estimated_portfolio_move

    move_column, impact_column = st.columns(2)
    move_column.metric("Estimated portfolio move", f"{estimated_portfolio_move:+.2%}")
    impact_column.metric("Estimated dollar impact", f"{estimated_dollar_impact:+,.2f} USD")

with simulation_tab:
    st.caption(f"1,000 simulated years · SPY shock: {spy_move_percent:+d}%")
    stock_daily_returns = closing_prices.pct_change(fill_method=None).dropna()
    starting_holdings = stock_values.iloc[-1]
    simulated_ending_values = []

    for simulation_number in range(1000):
        sampled_days = stock_daily_returns.sample(
            n=trading_days_per_year,
            replace=True,
            random_state=simulation_number,
        )

        growth_by_stock = (1 + sampled_days).prod(axis=0)
        ending_holdings = starting_holdings * growth_by_stock
        simulated_ending_values.append(ending_holdings.sum())

    simulated_values = pd.Series(simulated_ending_values)
    stressed_values = simulated_values * (1 + estimated_portfolio_move)

    summary = pd.DataFrame({
        "Baseline": [
            f"{(simulated_values < ending_value).mean():.1%}",
            f"${simulated_values.quantile(0.05):,.2f}",
            f"${simulated_values.median():,.2f}",
            f"${simulated_values.quantile(0.95):,.2f}",
        ],
        "Stressed": [
            f"{(stressed_values < ending_value).mean():.1%}",
            f"${stressed_values.quantile(0.05):,.2f}",
            f"${stressed_values.median():,.2f}",
            f"${stressed_values.quantile(0.95):,.2f}",
        ],
    }, index=["Probability of loss", "5th percentile", "Median", "95th percentile"])

    st.table(summary)

    chart_data = pd.DataFrame({
        "Baseline": simulated_values,
        "Stressed": stressed_values,
    }).melt(var_name="Scenario", value_name="Ending value")

    histogram = alt.Chart(chart_data).mark_bar(opacity=0.55).encode(
        x=alt.X("Ending value:Q", bin=alt.Bin(maxbins=30), title="Ending value (USD)"),
        y=alt.Y("count():Q", stack=None, title="Number of simulations"),
        color="Scenario:N",
    )

    st.subheader("Simulated ending balances")
    st.altair_chart(histogram)
    with st.expander("Historical holdout check"):
        holdout_prices = closing_prices.iloc[-(trading_days_per_year + 1):]

        if (
            len(holdout_prices) < trading_days_per_year + 1
            or holdout_prices.isna().any().any()
        ):
            st.info("This check needs 252 trading days with complete price data.")
        else:
            cutoff_date = holdout_prices.index[0]
            training_prices = closing_prices.loc[:cutoff_date]
            training_returns = training_prices.pct_change(fill_method=None).dropna()

            if len(training_returns) < trading_days_per_year:
                st.info("This check needs at least one year of returns before the cutoff.")
            else:
                holdout_starting_holdings = stock_values.loc[cutoff_date]
                holdout_simulated_values = []

                for simulation_number in range(1000):
                    sampled_days = training_returns.sample(
                        n=trading_days_per_year,
                        replace=True,
                        random_state=simulation_number,
                    )
                    growth_by_stock = (1 + sampled_days).prod(axis=0)
                    ending_holdings = holdout_starting_holdings * growth_by_stock
                    holdout_simulated_values.append(ending_holdings.sum())

                outcomes = pd.Series(holdout_simulated_values)
                lower, median, upper = outcomes.quantile([0.05, 0.50, 0.95])

                st.caption(f"Holdout period: {cutoff_date:%b %d, %Y} to {last_date:%b %d, %Y}")
                st.table(pd.DataFrame({
                    "Outcome": ["Simulated 5th percentile", "Simulated median",
                                "Simulated 95th percentile", "Actual ending value"],
                    "Ending value (USD)": [
                        f"${lower:,.2f}", f"${median:,.2f}",                    f"${upper:,.2f}", f"${ending_value:,.2f}",
                    ],
                }))
with allocation_tab:
    st.subheader("Equal weight vs. your allocation")
    st.caption(
        "Set the starting weight for each stock. Both portfolios buy and hold, "
        "so their weights can drift as prices change."
    )

    weight_columns = st.columns(number_of_stocks)
    custom_weights_percent = {}

    for column, ticker in zip(weight_columns, selected_stocks):
        custom_weights_percent[ticker] = column.number_input(
            f"{ticker} weight (%)",
            min_value=0,
            max_value=100,
            value=100 // number_of_stocks,
            step=1,
            key=f"allocation_weight_{ticker}",
        )

    weight_total = sum(custom_weights_percent.values())

    if weight_total != 100:
        st.warning(f"Your weights add up to {weight_total}%. Adjust them to total 100%.")
    else:
        custom_weights = pd.Series(custom_weights_percent) / 100
        custom_starting_holdings = portfolio_value * custom_weights
        custom_stock_values = growth_factors * custom_starting_holdings

        allocation_history = pd.DataFrame({
            "Equal weight": portfolio_history,
            "Your allocation": custom_stock_values.sum(
                axis=1,
                min_count=number_of_stocks,
            ),
        })

        shared_values = allocation_history.dropna()
        shared_returns = allocation_history.pct_change(fill_method=None).dropna()

        years = (shared_values.index[-1] - shared_values.index[0]).days / 365.25

        if years <= 0 or len(shared_returns) < 2:
            st.info("More shared price history is needed to compare the allocations.")
        else:
            growth = shared_values.iloc[-1] / shared_values.iloc[0]
            annualized_return = growth ** (1 / years) - 1
            annualized_volatility = shared_returns.std() * trading_days_per_year ** 0.5
            drawdown = shared_values / shared_values.cummax() - 1

            allocation_summary = pd.DataFrame({
                "Annualized return": annualized_return,
                "Annualized volatility": annualized_volatility,
                "Maximum drawdown": drawdown.min(),
            }).T

            st.table(allocation_summary.style.format("{:.2%}"))
            st.line_chart(allocation_history)
            st.subheader("What drives portfolio risk?")

            daily_stock_returns = closing_prices.pct_change(fill_method=None).dropna()
            covariance = daily_stock_returns.cov()

            equal_weights = pd.Series(1 / number_of_stocks, index=selected_stocks)

            equal_covariance = covariance @ equal_weights
            custom_covariance = covariance @ custom_weights

            equal_variance = equal_weights.dot(equal_covariance)
            custom_variance = custom_weights.dot(custom_covariance)

            if equal_variance > 0 and custom_variance > 0:
                risk_breakdown = pd.DataFrame({
                    "Equal capital weight": equal_weights,
                    "Equal risk share": equal_weights * equal_covariance / equal_variance,
                    "Custom capital weight": custom_weights,
                    "Custom risk share": custom_weights * custom_covariance / custom_variance,
                })

                st.table(risk_breakdown.style.format("{:.1%}"))
                st.caption(
                    "Risk shares use starting weights and historical daily stock "
                    "returns. Each risk-share column adds to 100% before rounding."
                )
            else:
                st.info("Risk shares need positive estimated volatility for both allocations.")