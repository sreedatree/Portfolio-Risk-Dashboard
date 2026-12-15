import numpy as np
from stress_testing import calculate_stress_test, STRESS_SCENARIOS

tickers = ["AAPL", "MSFT", "NVDA", "JPM", "JNJ", "XOM"]

weights = [1 / 6] * 6

sectors = [
    "Technology",
    "Technology",
    "Technology",
    "Financial Services",
    "Healthcare",
    "Energy"
]

portfolio_value = 10000

for scenario in STRESS_SCENARIOS:

    result = calculate_stress_test(
        tickers,
        weights,
        sectors,
        scenario,
        portfolio_value
    )

    print(f"\nScenario: {scenario}")
    print(f"Portfolio Impact: {result['Portfolio Impact']:.2%}")
    print(f"Original Value: ${result['Original Value']:,.2f}")
    print(f"Estimated Change: ${result['Estimated Change']:,.2f}")
    print(f"Stressed Value: ${result['Stressed Value']:,.2f}")

    print("-" * 45)


expected_impacts = {
    "Market Correction": -0.10,
    "Bear Market": -0.20,
    "Severe Market Crash": -0.35,
    "Technology Sector Crash": -0.15,
    "Energy Sector Crash": -0.05,
    "Financial Sector Crisis": -0.25 / 6
}

for scenario, expected_impact in expected_impacts.items():

    result = calculate_stress_test(
        tickers,
        weights,
        sectors,
        scenario,
        portfolio_value
    )

    assert np.isclose(
        result["Portfolio Impact"],
        expected_impact
    )

    assert np.isclose(
        result["Stressed Value"],
        portfolio_value * (1 + expected_impact)
    )

    assert np.isclose(
        result["Holdings"]["Estimated Change"].sum(),
        result["Estimated Change"]
    )

print("\nAll stress testing checks passed!")