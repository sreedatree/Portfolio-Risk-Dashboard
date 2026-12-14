import numpy as np
from scipy.optimize import minimize
from calculations import calculate_returns


def portfolio_statistics(weights, annual_returns, covariance_matrix):

    portfolio_return = np.dot(weights, annual_returns)

    portfolio_volatility = np.sqrt(
        np.dot(weights.T, np.dot(covariance_matrix, weights))
    )

    return portfolio_return, portfolio_volatility


def optimize_portfolio(prices, strategy="min_volatility"):

    returns = calculate_returns(prices)

    annual_returns = returns.mean() * 252
    covariance_matrix = returns.cov() * 252

    num_assets = len(returns.columns)

    initial_weights = np.array(
        [1 / num_assets] * num_assets
    )

    risk_free_rate = 0.02

    bounds = tuple(
        (0, 1) for _ in range(num_assets)
    )

    constraints = {
        "type": "eq",
        "fun": lambda weights: np.sum(weights) - 1
    }

    def minimize_volatility(weights):

        _, volatility = portfolio_statistics(
            weights,
            annual_returns,
            covariance_matrix
        )

        return volatility

    def negative_sharpe_ratio(weights):

        portfolio_return, volatility = portfolio_statistics(
            weights,
            annual_returns,
            covariance_matrix
        )

        if volatility == 0:
            return np.inf

        sharpe_ratio = (
            portfolio_return - risk_free_rate
        ) / volatility

        return -sharpe_ratio

    if strategy == "min_volatility":
        objective = minimize_volatility

    elif strategy == "max_sharpe":
        objective = negative_sharpe_ratio

    else:
        raise ValueError("Invalid optimization strategy.")

    result = minimize(
        objective,
        initial_weights,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints
    )

    if not result.success:
        raise ValueError(
            f"Optimization failed: {result.message}"
        )

    return result.x