import pandas as pd
import numpy as np


STRESS_SCENARIOS = {
    "Market Correction": {
        "market_shock": -0.10,
        "sector_shocks": {}
    },

    "Bear Market": {
        "market_shock": -0.20,
        "sector_shocks": {}
    },

    "Severe Market Crash": {
        "market_shock": -0.35,
        "sector_shocks": {}
    },

    "Technology Sector Crash": {
        "market_shock": 0.0,
        "sector_shocks": {
            "Technology": -0.30
        }
    },

    "Energy Sector Crash": {
        "market_shock": 0.0,
        "sector_shocks": {
            "Energy": -0.30
        }
    },

    "Financial Sector Crisis": {
        "market_shock": 0.0,
        "sector_shocks": {
            "Financial Services": -0.25
        }
    }
}


def calculate_stress_test(
    tickers,
    weights,
    sectors,
    scenario,
    portfolio_value=10000
):

    if scenario not in STRESS_SCENARIOS:
        raise ValueError("Invalid stress scenario.")

    weights = np.asarray(weights, dtype=float)

    if not len(tickers) == len(weights) == len(sectors):
        raise ValueError("Portfolio data lengths must match.")

    if not np.all(np.isfinite(weights)):
        raise ValueError("Portfolio weights must be finite.")

    if np.any(weights < 0) or not np.isclose(weights.sum(), 1):
        raise ValueError("Invalid portfolio weights.")

    if not np.isfinite(portfolio_value) or portfolio_value < 0:
        raise ValueError("Invalid portfolio value.")

    scenario_data = STRESS_SCENARIOS[scenario]

    market_shock = scenario_data["market_shock"]
    sector_shocks = scenario_data["sector_shocks"]

    results = []

    for ticker, weight, sector in zip(
        tickers, weights, sectors
    ):

        stock_shock = sector_shocks.get(
            sector,
            market_shock
        )

        contribution = weight * stock_shock

        holding_value = portfolio_value * weight

        estimated_change = holding_value * stock_shock

        results.append({
            "Ticker": ticker,
            "Sector": sector,
            "Weight": weight,
            "Stress Impact": stock_shock,
            "Portfolio Contribution": contribution,
            "Estimated Change": estimated_change
        })

    results_df = pd.DataFrame(results)

    portfolio_impact = results_df[
        "Portfolio Contribution"
    ].sum()

    estimated_change = portfolio_value * portfolio_impact

    stressed_value = portfolio_value + estimated_change

    return {
        "Scenario": scenario,
        "Portfolio Impact": portfolio_impact,
        "Original Value": portfolio_value,
        "Estimated Change": estimated_change,
        "Stressed Value": stressed_value,
        "Holdings": results_df
    }

def compare_stress_scenarios(
    tickers,
    weights,
    sectors,
    portfolio_value=10000
):

    comparison = []

    for scenario in STRESS_SCENARIOS:

        result = calculate_stress_test(
            tickers,
            weights,
            sectors,
            scenario,
            portfolio_value
        )

        comparison.append({
            "Scenario": scenario,
            "Portfolio Impact": result["Portfolio Impact"],
            "Estimated Loss": -result["Estimated Change"],
            "Remaining Value": result["Stressed Value"]
        })

    return pd.DataFrame(comparison).sort_values(
        "Portfolio Impact"
    ).reset_index(drop=True)