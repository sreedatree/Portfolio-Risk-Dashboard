import numpy as np
from data_loader import load_prices
from portfolio_optimization import optimize_portfolio

tickers = ["AAPL", "MSFT", "NVDA", "JPM", "JNJ", "XOM"]

prices = load_prices(tickers)

print("Minimum Volatility Portfolio:")

min_vol_weights = optimize_portfolio(
    prices,
    strategy="min_volatility"
)

for ticker, weight in zip(prices.columns, min_vol_weights):
    print(f"{ticker}: {weight:.2%}")

print(f"Total Weight: {sum(min_vol_weights):.2%}")


print("\nMaximum Sharpe Ratio Portfolio:")

max_sharpe_weights = optimize_portfolio(
    prices,
    strategy="max_sharpe"
)

for ticker, weight in zip(prices.columns, max_sharpe_weights):
    print(f"{ticker}: {weight:.2%}")

print(f"Total Weight: {sum(max_sharpe_weights):.2%}")


# Verify that both portfolios satisfy the allocation constraints.
for weights in [min_vol_weights, max_sharpe_weights]:
    assert np.isclose(sum(weights), 1)
    assert np.all(weights >= -1e-8)
    assert np.all(weights <= 1 + 1e-8)

print("\nAll allocation checks passed!")

from portfolio_optimization import compare_optimized_portfolios

current_weights = np.ones(len(prices.columns)) / len(prices.columns)

comparison = compare_optimized_portfolios(
    prices,
    current_weights
)

current = comparison["Current Portfolio"]
min_vol = comparison["Minimum Volatility"]
max_sharpe = comparison["Maximum Sharpe Ratio"]

tolerance = 1e-6

assert min_vol["Annual Volatility"] <= (
    current["Annual Volatility"] + tolerance
)

assert min_vol["Annual Volatility"] <= (
    max_sharpe["Annual Volatility"] + tolerance
)

assert max_sharpe["Sharpe Ratio"] >= (
    current["Sharpe Ratio"] - tolerance
)

assert max_sharpe["Sharpe Ratio"] >= (
    min_vol["Sharpe Ratio"] - tolerance
)

print("All optimization performance checks passed!")