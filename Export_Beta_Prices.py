import yfinance as yf

data = yf.download(
    ["PEP", "SPY"],
    start="2020-12-01",
    end="2025-12-27",
    auto_adjust=True,
    progress=False,
)

if data is None or data.empty:
    raise ValueError("No prices downloaded. Try again.")

prices = data["Close"].reindex(columns=["PEP", "SPY"]).dropna()

# Keep the last matching trading day in each month.
monthly = prices.groupby(prices.index.to_period("M")).tail(1)

if len(monthly) != 61:
    raise ValueError("Expected 61 monthly prices. Check the download.")

monthly.index.name = "Month"
monthly.to_csv("pepsico_beta_prices.csv")

print("Saved pepsico_beta_prices.csv")
