# Portfolio calculation utilities for returns, growth, risk, and allocation.

import pandas as pd
import numpy as np
from data_loader import load_market_data


def _align_weights(weights, tickers):
    """Align labeled weights to tickers; sequences must already use ticker order."""
    if isinstance(weights, (pd.Series, dict)):
        weights = pd.Series(weights, dtype=float)
        if not weights.index.is_unique or set(weights.index) != set(tickers):
            raise ValueError("Portfolio weights must match the price tickers exactly.")
        return weights.reindex(tickers)
    return pd.Series(weights, index=tickers, dtype=float)


TRADING_DAYS = 252
RISK_FREE_RATE = 0.02


def calculate_sharpe_ratio(annual_return, annual_volatility):
    if not np.isfinite(annual_volatility) or annual_volatility <= 0:
        return float("nan")
    return (annual_return - RISK_FREE_RATE) / annual_volatility


def usable_prices(prices):
    return prices.sort_index().where(lambda x: np.isfinite(x) & (x > 0)).dropna()


def align_prices(left, right):
    left, right = usable_prices(left).align(usable_prices(right), join="inner", axis=0)
    if len(left) < 3:
        raise ValueError("At least three shared usable price dates are required.")
    return left, right


def calculate_returns(prices):
    return usable_prices(prices).pct_change(fill_method=None).dropna()


def calculate_portfolio_returns(prices, weights):
    returns = calculate_returns(prices)
    if returns.empty:
        raise ValueError("Not enough usable price data to calculate portfolio returns.")
    return returns.dot(_align_weights(weights, returns.columns))


def normalized_growth(prices, weights):
    prices = usable_prices(prices)
    returns = calculate_portfolio_returns(prices, weights)
    return pd.concat([pd.Series([1.0], index=prices.index[:1]), (1 + returns).cumprod()])


def align_benchmark(prices, start_date=None, end_date=None):
    market = load_market_data(start_date=start_date, end_date=end_date)
    if isinstance(market, pd.DataFrame):
        market = market.iloc[:, 0]
    return align_prices(prices, market)


def calculate_portfolio_growth(prices, weights, start_date=None, end_date=None, market_prices=None):
    if market_prices is None:
        prices, market_prices = align_benchmark(prices, start_date, end_date)
    else:
        prices, market_prices = align_prices(prices, market_prices)
    return {"portfolio": normalized_growth(prices, weights),
            "benchmark": market_prices / market_prices.iloc[0]}


def calculate_portfolio_comparison(prices_a, weights_a, prices_b, weights_b, return_growth=False):
    prices_a, prices_b = align_prices(prices_a, prices_b)
    growth_a = normalized_growth(prices_a, weights_a)
    growth_b = normalized_growth(prices_b, weights_b)

    def metrics(prices, weights, growth):
        returns = calculate_portfolio_returns(prices, weights)
        volatility = returns.std() * TRADING_DAYS ** 0.5
        return [growth.iloc[-1] - 1, volatility,
                calculate_sharpe_ratio(returns.mean() * TRADING_DAYS, volatility),
                (growth / growth.cummax() - 1).min()]

    comparison = pd.DataFrame({
        "Metric": ["Total Return", "Volatility", "Sharpe Ratio", "Max Drawdown"],
        "Portfolio A": metrics(prices_a, weights_a, growth_a),
        "Portfolio B": metrics(prices_b, weights_b, growth_b)
    })
    if return_growth:
        return comparison, growth_a, growth_b
    return comparison


def calculate_correlation(prices):
    """Return the correlation matrix of stock daily returns."""
    returns = calculate_returns(prices)
    return returns.corr()


def calculate_sector_allocation(stock_info, weights):
    """Aggregate portfolio weights by each stock's reported sector."""

    allocation = {}

    aligned_weights = _align_weights(weights, [stock["Ticker"] for stock in stock_info])
    for stock, weight in zip(stock_info, aligned_weights):

        if weight <= 0:
            continue
        sector = stock["Sector"]

        if sector not in allocation:
            allocation[sector] = 0

        # Sum weights when multiple holdings belong to the same sector.
        allocation[sector] += weight

    return allocation


def calculate_rolling_volatility(prices, weights, window=30):
    """Calculate annualized rolling portfolio volatility over a trading-day window."""
    portfolio_returns = calculate_portfolio_returns(prices, weights)
    return portfolio_returns.rolling(window).std() * (252 ** 0.5)


def calculate_stock_performance(prices, tickers, weights):
    """Build a holdings table containing tickers, weights, and total returns."""

    # Measure each stock's price change from the first to the last observation.
    total_returns = (
        prices.iloc[-1] / prices.iloc[0] - 1
    )

    performance = pd.DataFrame({
        "Weight": _align_weights(weights, tickers),
        "Total Return": total_returns.reindex(tickers)
    }).rename_axis("Ticker").reset_index()

    return performance