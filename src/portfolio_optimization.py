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

def generate_efficient_frontier(prices, num_portfolios=2000):

    returns = calculate_returns(prices)

    annual_returns = returns.mean().to_numpy() * 252
    covariance_matrix = returns.cov().to_numpy() * 252

    num_assets = len(returns.columns)
    risk_free_rate = 0.02

    if num_assets < 2:
        raise ValueError(
            "At least two stocks are required."
        )

    simulated_returns = []
    simulated_volatilities = []
    simulated_sharpe_ratios = []

    rng = np.random.default_rng(42)

    for _ in range(num_portfolios):

        weights = rng.dirichlet(np.ones(num_assets))

        portfolio_return, volatility = portfolio_statistics(
            weights,
            annual_returns,
            covariance_matrix
        )

        sharpe_ratio = (
            (portfolio_return - risk_free_rate) / volatility
            if volatility > 0 else np.nan
        )

        simulated_returns.append(portfolio_return)
        simulated_volatilities.append(volatility)
        simulated_sharpe_ratios.append(sharpe_ratio)

    min_vol_weights = optimize_portfolio(
        prices,
        strategy="min_volatility"
    )

    min_vol_return, _ = portfolio_statistics(
        min_vol_weights,
        annual_returns,
        covariance_matrix
    )

    target_returns = np.linspace(
        min_vol_return,
        annual_returns.max(),
        50
    )

    frontier_returns = []
    frontier_volatilities = []

    bounds = [(0, 1)] * num_assets

    for target in target_returns:

        constraints = [
            {
                "type": "eq",
                "fun": lambda w: np.sum(w) - 1
            },
            {
                "type": "eq",
                "fun": lambda w, t=target:
                    np.dot(w, annual_returns) - t
            }
        ]

        result = minimize(
            lambda w: np.dot(
                w.T,
                np.dot(covariance_matrix, w)
            ),
            min_vol_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"ftol": 1e-10, "maxiter": 500}
        )

        if result.success:

            portfolio_return, volatility = portfolio_statistics(
                result.x,
                annual_returns,
                covariance_matrix
            )

            frontier_returns.append(portfolio_return)
            frontier_volatilities.append(volatility)

    if not frontier_returns:
        raise ValueError(
            "Unable to calculate the efficient frontier."
        )

    return {
        "returns": simulated_returns,
        "volatilities": simulated_volatilities,
        "sharpe_ratios": simulated_sharpe_ratios,
        "frontier_returns": frontier_returns,
        "frontier_volatilities": frontier_volatilities
    }

def compare_optimized_portfolios(prices, current_weights):

    returns = calculate_returns(prices)

    annual_returns = returns.mean().to_numpy() * 252
    covariance_matrix = returns.cov().to_numpy() * 252

    risk_free_rate = 0.02

    portfolios = {
        "Current Portfolio": np.asarray(current_weights),

        "Minimum Volatility": optimize_portfolio(
            prices,
            strategy="min_volatility"
        ),

        "Maximum Sharpe Ratio": optimize_portfolio(
            prices,
            strategy="max_sharpe"
        )
    }

    comparison = {}

    for name, weights in portfolios.items():

        annual_return, volatility = portfolio_statistics(
            weights,
            annual_returns,
            covariance_matrix
        )

        sharpe_ratio = (
            (annual_return - risk_free_rate) / volatility
            if volatility > 0 else np.nan
        )

        comparison[name] = {
            "Annual Return": annual_return,
            "Annual Volatility": volatility,
            "Sharpe Ratio": sharpe_ratio
        }

    return comparison