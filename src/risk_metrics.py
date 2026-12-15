# Calculate historical portfolio risk metrics using weighted daily returns.

from calculations import (calculate_portfolio_returns, calculate_sharpe_ratio,
                          align_benchmark, align_prices, normalized_growth,
                          TRADING_DAYS, RISK_FREE_RATE)
from data_loader import load_market_data


def calculate_beta(prices, start_date, end_date, weights, market_prices=None):
    if market_prices is None:
        prices, market_prices = align_benchmark(prices, start_date, end_date)
    else:
        prices, market_prices = align_prices(prices, market_prices)
    portfolio_returns = calculate_portfolio_returns(prices, weights)
    market_returns = market_prices.pct_change(fill_method=None).dropna()
    variance = market_returns.var()
    return portfolio_returns.cov(market_returns) / variance if variance > 0 else float("nan")


def calculate_max_drawdown(prices, weights):
    """
    Calculate the largest historical percentage decline
    from a previous portfolio peak.
    """

    # Calculate weighted daily portfolio returns.
    portfolio_returns = calculate_portfolio_returns(prices, weights)

    # Convert daily returns into cumulative portfolio growth.
    portfolio_growth = normalized_growth(prices, weights)

    # Track the highest portfolio value reached up to each date.
    rolling_max = portfolio_growth.cummax()

    # Calculate the percentage decline from the previous peak.
    drawdown = (
        portfolio_growth - rolling_max
    ) / rolling_max

    # Return the most negative drawdown observed.
    return drawdown.min()


def calculate_sortino_ratio(prices, weights):
    """
    Calculate the Sortino ratio using downside volatility
    to evaluate risk-adjusted portfolio performance.
    """

    portfolio_returns = calculate_portfolio_returns(prices, weights)

    # Assume a 2% annual risk-free rate and TRADING_DAYS trading days per year.
    risk_free_rate = RISK_FREE_RATE
    daily_risk_free_rate = risk_free_rate / TRADING_DAYS

    # Calculate returns above or below the daily risk-free threshold.
    excess_returns = portfolio_returns - daily_risk_free_rate

    # Isolate returns that fall below the risk-free threshold.
    downside_returns = excess_returns[excess_returns < 0]

    # Annualize the standard deviation of downside returns.
    downside_deviation = downside_returns.std() * (TRADING_DAYS ** 0.5)

    # Avoid division by zero when downside volatility is zero.
    if downside_deviation == 0:
        return 0

    # Convert average daily portfolio returns into an annualized return.
    annual_return = portfolio_returns.mean() * TRADING_DAYS

    # Sortino Ratio = Excess Annual Return / Downside Deviation.
    return (annual_return - risk_free_rate) / downside_deviation


def calculate_value_at_risk(prices, weights, confidence_level=0.95):
    """
    Calculate historical Value at Risk (VaR) using the
    lower percentile of daily portfolio returns.
    """

    portfolio_returns = calculate_portfolio_returns(prices, weights)

    # At 95% confidence, use the fifth percentile of daily returns.
    # Approximately 5% of historical returns fall below this threshold.
    return portfolio_returns.quantile(1 - confidence_level)


def calculate_risk_metrics(prices, start_date, end_date, weights, market_prices=None):
    """
    Calculate and combine key portfolio performance and risk metrics,
    including annual return, volatility, Sharpe ratio, beta,
    maximum drawdown, Sortino ratio, and Value at Risk.
    """

    # Calculate weighted daily portfolio returns.
    portfolio_returns = calculate_portfolio_returns(prices, weights)

    # Annualize average daily returns using TRADING_DAYS trading days.
    annual_return = portfolio_returns.mean() * TRADING_DAYS

    # Annualize daily volatility using the square root of TRADING_DAYS.
    volatility = portfolio_returns.std() * (TRADING_DAYS ** 0.5)

    # Assume a 2% annual risk-free rate.
    risk_free_rate = RISK_FREE_RATE

    # Sharpe Ratio = (Annual Return - Risk-Free Rate) / Volatility.
    sharpe_ratio = calculate_sharpe_ratio(annual_return, volatility)

    # Measure portfolio sensitivity relative to the market benchmark.
    beta = calculate_beta(prices, start_date, end_date, weights, market_prices)

    # Calculate the portfolio's largest historical decline.
    max_drawdown = calculate_max_drawdown(prices, weights)

    # Evaluate performance relative to downside volatility.
    sortino_ratio = calculate_sortino_ratio(prices, weights)

    # Estimate the historical daily loss threshold at 95% confidence.
    value_at_risk = calculate_value_at_risk(
        prices,
        weights
    )

    # Return all calculated metrics for use throughout the dashboard.
    return {
        "Annual Return": annual_return,
        "Volatility": volatility,
        "Sharpe Ratio": sharpe_ratio,
        "Beta": beta,
        "Max Drawdown": max_drawdown,
        "Sortino Ratio": sortino_ratio,
        "Value at Risk": value_at_risk
    }