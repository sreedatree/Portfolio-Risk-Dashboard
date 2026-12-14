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