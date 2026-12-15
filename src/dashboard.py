import streamlit as st
import pandas as pd
import numpy as np
from data_loader import load_prices
from risk_metrics import calculate_risk_metrics
from risk_analysis import generate_risk_analysis
from charts import portfolio_growth_chart
from charts import portfolio_comparison_chart
from charts import correlation_heatmap
from charts import sector_allocation_chart
from charts import rolling_volatility_chart
from charts import risk_profile_chart
from charts import optimization_allocation_chart
from charts import efficient_frontier_chart
from insights import generate_insights
from stock_info import get_stock_info
from health_score import calculate_health_score
from calculations import calculate_portfolio_growth, align_benchmark, TRADING_DAYS
from calculations import calculate_portfolio_comparison
from calculations import calculate_correlation
from calculations import calculate_sector_allocation
from calculations import calculate_rolling_volatility
from calculations import calculate_stock_performance
from calculations import calculate_portfolio_returns
from executive_summary import generate_executive_summary
from portfolio_optimization import compare_optimized_portfolios
from portfolio_optimization import optimize_portfolio
from portfolio_optimization import (
    generate_efficient_frontier,
    portfolio_statistics
)
from stress_testing import (
    calculate_stress_test,
    STRESS_SCENARIOS
)
from stress_testing import compare_stress_scenarios
from charts import stress_scenario_comparison_chart
from charts import stress_value_chart
from charts import stress_contribution_chart


def section_header(title, caption):
    """Display a consistent section title and supporting caption."""
    st.subheader(title)
    st.caption(caption)


# Configure the page layout and introductory heading.
st.set_page_config(
    page_title="Portfolio Risk Dashboard",
    layout="wide"
)

st.title("Portfolio Risk Dashboard")
st.caption(
    "Analyze portfolio performance, risk, diversification, and sector exposure using live market data."
)
st.divider()

# Sidebar: select the historical period used throughout the dashboard.
st.sidebar.header("Portfolio Settings")

start_year = st.sidebar.selectbox(
    "Start Year",
    [2022, 2023, 2024],
    index=0
)

end_year = st.sidebar.selectbox(
    "End Year",
    [2023, 2024, 2025],
    index=2
)

# Prevent calculations with an invalid date range.
if start_year >= end_year:
    st.error("The end year must be after the start year.")
    st.stop()


# Portfolio builder: initialize holdings and provide a reset option.
st.sidebar.header("Portfolio Builder")

default_tickers = ["AAPL", "MSFT", "NVDA", "JPM", "JNJ", "XOM"]

reset_col, add_col = st.sidebar.columns(2)

with reset_col:
    if st.button("🔄 Reset"):
        st.session_state.portfolio = default_tickers.copy()
        st.rerun()

# Session state preserves holdings and the ticker input across reruns.
if "portfolio" not in st.session_state:
    st.session_state.portfolio = default_tickers.copy()

if "new_ticker" not in st.session_state:
    st.session_state.new_ticker = ""

# Callbacks run before widgets are created on the next run, so clearing the
# input here is supported by Streamlit's session-state lifecycle.
def add_stock(start_date, end_date):
    ticker_to_add = st.session_state.new_ticker.strip().upper()
    st.session_state.pop("portfolio_error", None)
    if ticker_to_add == "":
        return
    elif ticker_to_add in st.session_state.portfolio:
        st.session_state.portfolio_error = f"Ticker '{ticker_to_add}' is already in the portfolio."
    else:
        try:
            validation_info = get_stock_info([ticker_to_add])
            if not validation_info or validation_info[0]["Company"] == "Invalid Ticker":
                st.session_state.portfolio_error = f"Ticker '{ticker_to_add}' is invalid."
                return
            load_prices([ticker_to_add], start_date, end_date)
        except ValueError as error:
            st.session_state.portfolio_error = f"Unable to add '{ticker_to_add}': {error}"
            return
        except Exception:
            st.session_state.portfolio_error = f"Unable to validate '{ticker_to_add}'. Please try again."
            return
        st.session_state.portfolio.append(ticker_to_add)
        st.session_state.new_ticker = ""


# Validate both instrument metadata and historical prices before adding a stock.
st.sidebar.text_input("Add Stock", key="new_ticker")
st.sidebar.button(
    "Add", on_click=add_stock,
    args=(f"{start_year}-01-01", f"{end_year}-01-01")
)
if error := st.session_state.pop("portfolio_error", None):
    st.sidebar.error(error)

st.sidebar.divider()

# List current holdings with company-name tooltips and removal controls.
st.sidebar.markdown("### Current Holdings")

stock_info = get_stock_info(st.session_state.portfolio)

for ticker in st.session_state.portfolio.copy():
    company_name = next((item["Company"] for item in stock_info if item["Ticker"] == ticker), "Unknown Company")
    col1, col2 = st.sidebar.columns([6, 1])
    col1.markdown(
        f'<span title="{company_name}"><strong>{ticker}</strong></span>',
        unsafe_allow_html=True,
    )

    if col2.button("✕", key=f"remove_{ticker}", type="secondary"):
        st.session_state.portfolio.remove(ticker)
        st.rerun()

tickers = st.session_state.portfolio

if not tickers:
    st.sidebar.info("Add at least one stock to build your portfolio, or click Reset.")
    st.stop()

# Initialize equal allocations, then let users adjust each holding's weight.
default_weight = 1 / len(tickers)

weights = []

for ticker in tickers:
    weight = st.sidebar.slider(
        ticker,
        min_value=0.0,
        max_value=1.0,
        value=float(default_weight),
        step=0.01
    )
    weights.append(weight)

total_weight = sum(weights)

if total_weight == 0:
    st.sidebar.error("Please give at least one stock a weight greater than 0.")
    st.stop()

# Normalize allocations to sum to 100%, regardless of slider totals.
weights = pd.Series([w / total_weight for w in weights], index=tickers)

st.sidebar.markdown("#### Normalized Allocation")

for ticker, weight in zip(tickers, weights):
    st.sidebar.caption(f"{ticker}: **{weight:.1%}**")

# Fetch historical prices and compute core analytics with error handling.
with st.spinner("Loading market data..."):

    try:

        prices = load_prices(
            tickers,
            start_date=f"{start_year}-01-01",
            end_date=f"{end_year}-01-01"
        )
        
        prices = prices.reindex(columns=tickers)

        if prices.isna().all().any():
            raise ValueError("Historical data is unavailable for one or more stocks.")

        raw_prices = prices.copy()
        prices, market_prices = align_benchmark(
            prices, f"{start_year}-01-01", f"{end_year}-01-01"
        )

        portfolio_growth = calculate_portfolio_growth(
            prices,
            weights,
            start_date=f"{start_year}-01-01",
            end_date=f"{end_year}-01-01",
            market_prices=market_prices
        )

        corr_matrix = calculate_correlation(prices)

        metrics = calculate_risk_metrics(
            prices,
            start_date=f"{start_year}-01-01",
            end_date=f"{end_year}-01-01",
            weights=weights,
            market_prices=market_prices
        )

        stock_performance = calculate_stock_performance(
            prices,
            tickers,
            weights
        )

    except ValueError as e:
        st.error(f"Unable to load market data: {e}")
        st.stop()

    except Exception as e:

        st.error(
            "Unable to load market data. Please check your internet connection or try again."
        )

        st.exception(e)
        st.stop()

st.sidebar.divider()

st.sidebar.info(
    """
    **Portfolio Risk Dashboard**

    This application analyzes historical portfolio performance using professional financial metrics including annual return, volatility, Sharpe Ratio, Beta, and Maximum Drawdown.

    Data Source: Yahoo Finance
    """
)

# Main dashboard: compare total portfolio return with the S&P 500.
section_header(
    "Portfolio Metrics",
    "Key performance and risk metrics calculated from historical returns."
)

st.caption(f"Effective analysis period: {prices.index[0]:%Y-%m-%d} to {prices.index[-1]:%Y-%m-%d}")
st.caption("Sharpe ratio assumes a 2% annual risk-free rate and 252 trading days.")

portfolio_return = portfolio_growth["portfolio"].iloc[-1] - 1
benchmark_return = portfolio_growth["benchmark"].iloc[-1] - 1
outperformance = portfolio_return - benchmark_return

col1, col2, col3 = st.columns(3)

col1.metric(
    "Portfolio Return",
    f"{portfolio_return:.2%}"
)

col2.metric(
    "S&P 500 Return",
    f"{benchmark_return:.2%}"
)

col3.metric(
    "Outperformance",
    f"{outperformance:.2%}"
)

st.divider()

# Display volatility, market sensitivity, risk-adjusted returns, and downside risk.
st.markdown("### Risk Metrics")

risk1, risk2, risk3, risk4 = st.columns(4)

risk1.metric(
    "Volatility",
    f"{metrics['Volatility']:.2%}"
)

risk2.metric(
    "Beta",
    f"{metrics['Beta']:.2f}"
)

risk3.metric(
    "Sharpe Ratio",
    f"{metrics['Sharpe Ratio']:.2f}"
)

risk4.metric(
    "Sortino Ratio",
    f"{metrics['Sortino Ratio']:.2f}"
)

risk5, risk6 = st.columns(2)

risk5.metric(
    "Max Drawdown",
    f"{metrics['Max Drawdown']:.2%}"
)

risk6.metric(
    "Value at Risk (95%)",
    f"{metrics['Value at Risk']:.2%}"
)

# Aggregate holdings by sector for concentration analysis.
sector_allocation = calculate_sector_allocation(
    stock_info,
    weights
)

# Identify the strongest and weakest stocks and largest exposures.
section_header(
    "Portfolio Summary",
    "Highlights of your portfolio's strongest and weakest performers."
)

best_stock = stock_performance.loc[
    stock_performance["Total Return"].idxmax()
]

worst_stock = stock_performance.loc[
    stock_performance["Total Return"].idxmin()
]

largest_holding = stock_performance.loc[
    stock_performance["Weight"].idxmax()
]

largest_sector = max(
    sector_allocation.items(),
    key=lambda x: x[1]
)

summary1, summary2, summary3, summary4 = st.columns(4)

summary1.metric(
    "Best Performer",
    best_stock["Ticker"],
    f"{best_stock['Total Return']:.2%}"
)

summary2.metric(
    "Worst Performer",
    worst_stock["Ticker"],
    f"{worst_stock['Total Return']:.2%}"
)

summary3.metric(
    "Largest Holding",
    largest_holding["Ticker"],
    f"{largest_holding['Weight']:.1%}"
)

summary4.metric(
    "Largest Sector",
    largest_sector[0],
    f"{largest_sector[1]:.1%}"
)

st.divider()

# Prepare rolling volatility, health scores, and explanatory insights.
rolling_vol = calculate_rolling_volatility(
    prices,
    weights
)
insights = generate_insights(
    metrics,
    sector_allocation
)

health = calculate_health_score(
    metrics,
    sector_allocation,
    weights
)

risk_analysis = generate_risk_analysis(metrics)

st.divider()

# Translate technical risk statistics into plain-English interpretations.
section_header(
    "Risk Analysis",
    "Plain-English interpretations of your portfolio's historical risk metrics."
)

with st.container(border=True):
    for analysis in risk_analysis:
        st.write(analysis)

executive = generate_executive_summary(
    metrics,
    health,
    best_stock,
    largest_sector,
    largest_holding
)

st.divider()

# Render a visual overview of the calculated risk indicators.
section_header(
    "Risk Profile",
    "Visual overview of your portfolio's historical risk indicators."
)

risk_fig = risk_profile_chart(metrics)

st.plotly_chart(
    risk_fig,
    use_container_width=True
)

# Present a concise summary of portfolio results and overall health.
section_header(
    "Executive Summary",
    "A high-level overview of your portfolio's performance, risk, and diversification."
)

with st.container(border=True):

    st.markdown(executive["summary"])

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Key Highlights")

        st.write(f"**Best Performer:** {executive['best_stock']} ({executive['best_return']:.2%})")
        st.write(f"**Largest Sector:** {executive['largest_sector']} ({executive['sector_weight']:.1%})")

    with col2:
        st.markdown("#### Portfolio Health")

        st.write(f"**Health Grade:** {health['grade']}")
        st.write(f"**Risk Level:** {health['risk']}")

# Display interactive charts for growth, correlation, sectors, and volatility.
section_header(
    "Portfolio Visualizations",
    "Interactive charts showing portfolio growth, correlations, and sector exposure."
)

col_left, col_right = st.columns(2)

with col_left:
    growth_fig = portfolio_growth_chart(portfolio_growth)
    st.plotly_chart(growth_fig, use_container_width=True)

with col_right:
    heatmap_fig = correlation_heatmap(corr_matrix)
    st.plotly_chart(heatmap_fig, use_container_width=True)

st.divider()

bottom_left, bottom_right = st.columns(2)

with bottom_left:
    sector_fig = sector_allocation_chart(sector_allocation)
    st.plotly_chart(
        sector_fig,
        use_container_width=True
    )

with bottom_right:
    vol_fig = rolling_volatility_chart(rolling_vol)
    st.plotly_chart(
        vol_fig,
        use_container_width=True
    )

st.divider()

# Format each holding's allocation and return for a readable data table.
st.subheader("Portfolio Holdings")

display_df = stock_performance.copy()

display_df["Weight"] = display_df["Weight"].map(
    lambda x: f"{x:.1%}"
)

display_df["Total Return"] = display_df["Total Return"].map(
    lambda x: f"{x:.2%}"
)

display_df = display_df.merge(
    pd.DataFrame(stock_info),
    on="Ticker"
)

display_df = display_df[
    [
        "Company",
        "Ticker",
        "Sector",
        "Weight",
        "Total Return"
    ]
]

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Show the composite health score and its corresponding grade and risk level.
section_header(
    "Portfolio Health",
    "Evaluate the overall quality of your portfolio."
)

with st.container(border=True):
    # Overall Score
    score_col1, score_col2 = st.columns([1, 3])

    with score_col1:
        st.metric(
            "Overall Score",
            f"{health['score']}/100"
        )

    with score_col2:

        metric1, metric2 = st.columns(2)

        metric1.metric(
            "Grade",
            health["grade"]
        )

        metric2.metric(
            "Risk",
            health["risk"]
        )

    st.divider()

    st.markdown("### Strengths")
    if health["strengths"]:
        for item in health["strengths"]:
            st.success(item)
    else:
        st.info("No strengths identified by the current scoring criteria.")

    st.divider()

# Generate actionable recommendations using concentration and risk thresholds.
st.markdown("### Recommendations")

recommendations = []

if largest_holding["Weight"] > 0.35:
    recommendations.append(
        f"Reduce exposure to {largest_holding['Ticker']} to improve diversification."
    )

if largest_sector[1] > 0.50:
    recommendations.append(
        f"{largest_sector[0]} concentration is high. Consider adding holdings in other sectors."
    )

if metrics["Beta"] > 1.2:
    recommendations.append(
        "Portfolio sensitivity to market movements is elevated."
    )

if metrics["Sharpe Ratio"] < 1:
    recommendations.append(
        "Look for investments with stronger risk-adjusted returns."
    )

if not recommendations:
    recommendations.append(
        "Your portfolio appears well balanced. No major concerns detected."
    )

for recommendation in recommendations:
    st.warning(recommendation)

st.markdown("### Portfolio Health Insights")
for item in health["insights"]:
    st.info(item)
if not health["insights"]:
    st.info("No additional concentration concerns identified.")

st.divider()

# Compare the current portfolio against a second, equally weighted portfolio.
section_header(
    "Portfolio Comparison",
    "Compare your current portfolio with a second portfolio."
)

st.markdown("### Portfolio B")

portfolio_b_input = st.text_input(
    "Enter Portfolio B tickers",
    value="AAPL, MSFT, JNJ",
    help="Enter ticker symbols separated by commas."
)

portfolio_b_tickers = list(dict.fromkeys(
    ticker.strip().upper()
    for ticker in portfolio_b_input.split(",")
    if ticker.strip()
))

if portfolio_b_tickers:

    try:
        portfolio_b_prices = load_prices(
            portfolio_b_tickers,
            start_date=f"{start_year}-01-01",
            end_date=f"{end_year}-01-01"
        )
        portfolio_b_weights = pd.Series(
            1 / len(portfolio_b_tickers), index=portfolio_b_tickers
        )
        comparison, portfolio_a_growth, portfolio_b_growth = calculate_portfolio_comparison(
            raw_prices, weights, portfolio_b_prices, portfolio_b_weights,
            return_growth=True
        )
    except ValueError as error:
        st.error(f"Unable to compare Portfolio B: {error}")
    except Exception:
        st.error("Unable to load Portfolio B market data. Please try again.")
    else:
        st.caption(f"Effective analysis period: {portfolio_a_growth.index[0]:%Y-%m-%d} to {portfolio_a_growth.index[-1]:%Y-%m-%d}")
        comparison_fig = portfolio_comparison_chart(portfolio_a_growth, portfolio_b_growth)
        st.plotly_chart(comparison_fig, use_container_width=True)
        st.dataframe(comparison, use_container_width=True, hide_index=True)

section_header(
    "Portfolio Optimization",
    "Explore alternative portfolio allocations using historical market data."
)

optimization_strategy = st.selectbox(
    "Optimization Strategy",
    ["Minimum Volatility", "Maximum Sharpe Ratio"],
    help="Choose the mathematical objective used to optimize your portfolio."
)

strategy_map = {
    "Minimum Volatility": "min_volatility",
    "Maximum Sharpe Ratio": "max_sharpe"
}

if optimization_strategy == "Minimum Volatility":
    st.caption(
        "Finds an allocation that minimizes historical portfolio volatility."
    )
else:
    st.caption(
        "Finds an allocation that maximizes historical risk-adjusted returns."
    )

try:
    optimized_weights = optimize_portfolio(
        prices,
        strategy=strategy_map[optimization_strategy]
    )

    optimization_results = pd.DataFrame({
        "Ticker": prices.columns,
        "Current Weight": weights,
        "Optimized Weight": optimized_weights
    })

    optimization_results["Weight Change"] = (
        optimization_results["Optimized Weight"]
        - optimization_results["Current Weight"]
    )

    st.dataframe(
        optimization_results.style.format({
            "Current Weight": "{:.2%}",
            "Optimized Weight": "{:.2%}",
            "Weight Change": "{:+.2%}"
        }),
        use_container_width=True,
        hide_index=True
    )

    allocation_fig = optimization_allocation_chart(
        optimization_results
    )

    st.plotly_chart(
        allocation_fig,
        use_container_width=True
    )

    st.caption(
        "Optimization results are based on historical data "
        "and do not guarantee future performance."
    )

except Exception as error:
    st.error(f"Portfolio optimization failed: {error}")

section_header(
    "Efficient Frontier",
    "Explore the relationship between portfolio risk and return."
)

if len(prices.columns) < 2:

    st.info(
        "Add at least two stocks to generate an efficient frontier."
    )

elif st.checkbox("Show Efficient Frontier"):

    try:

        with st.spinner("Calculating efficient frontier..."):

            frontier_data = generate_efficient_frontier(prices)

            returns = prices.pct_change().dropna()

            annual_returns = returns.mean().to_numpy() * TRADING_DAYS

            covariance_matrix = (
                returns.cov().to_numpy() * TRADING_DAYS
            )

            min_vol_weights = optimize_portfolio(
                prices,
                strategy="min_volatility"
            )

            max_sharpe_weights = optimize_portfolio(
                prices,
                strategy="max_sharpe"
            )

            portfolio_points = {
                "Current Portfolio": portfolio_statistics(
                    np.asarray(weights),
                    annual_returns,
                    covariance_matrix
                ),

                "Minimum Volatility": portfolio_statistics(
                    min_vol_weights,
                    annual_returns,
                    covariance_matrix
                ),

                "Maximum Sharpe Ratio": portfolio_statistics(
                    max_sharpe_weights,
                    annual_returns,
                    covariance_matrix
                )
            }

            frontier_fig = efficient_frontier_chart(
                frontier_data,
                portfolio_points
            )

            st.plotly_chart(
                frontier_fig,
                use_container_width=True
            )

        st.caption(
            "The efficient frontier is calculated using "
            "historical market data and does not predict "
            "future portfolio performance."
        )

    except Exception as error:

        st.error(
            f"Efficient frontier calculation failed: {error}"
        )

section_header(
    "Optimization Performance Comparison",
    "Compare the historical risk and return characteristics "
    "of your current portfolio and optimized alternatives."
)

try:

    optimization_comparison = compare_optimized_portfolios(
        prices,
        weights
    )

    comparison_df = pd.DataFrame(
        optimization_comparison
    ).T

    st.dataframe(
        comparison_df.style.format({
            "Annual Return": "{:.2%}",
            "Annual Volatility": "{:.2%}",
            "Sharpe Ratio": "{:.2f}"
        }),
        use_container_width=True
    )

    current = optimization_comparison["Current Portfolio"]
    min_vol = optimization_comparison["Minimum Volatility"]
    max_sharpe = optimization_comparison["Maximum Sharpe Ratio"]

    volatility_reduction = (
        current["Annual Volatility"]
        - min_vol["Annual Volatility"]
    )

    sharpe_improvement = (
        max_sharpe["Sharpe Ratio"]
        - current["Sharpe Ratio"]
    )

    return_change = (
        max_sharpe["Annual Return"]
        - current["Annual Return"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Volatility Reduction",
        f"{volatility_reduction * 100:.2f} pp",
        help="Reduction in annualized volatility under "
             "the minimum volatility strategy."
    )

    col2.metric(
        "Sharpe Ratio Improvement",
        f"{sharpe_improvement:+.2f}",
        help="Change in historical risk-adjusted return "
             "under the maximum Sharpe ratio strategy."
    )

    col3.metric(
        "Annual Return Change",
        f"{return_change * 100:+.2f} pp",
        help="Change in annualized historical return "
             "under the maximum Sharpe ratio strategy."
    )

    st.caption(
        "These comparisons reflect historical, in-sample "
        "optimization results and do not guarantee future performance."
    )


except Exception as error:

    st.error(f"Unable to compare optimized portfolios: {error}")

section_header(
    "Portfolio Stress Testing",
    "Evaluate how your portfolio could respond to "
    "hypothetical adverse market conditions."
)

scenario_col, value_col = st.columns(2)

with scenario_col:
    selected_scenario = st.selectbox(
        "Stress Scenario",
        list(STRESS_SCENARIOS.keys()),
        help="Select a hypothetical market or sector decline."
    )

with value_col:
    portfolio_value = st.number_input(
        "Portfolio Value ($)",
        min_value=100.0,
        value=10000.0,
        step=1000.0,
        format="%.2f"
    )

try:

    sector_lookup = {
        stock["Ticker"]: stock["Sector"]
        for stock in stock_info
    }

    sectors = [
        sector_lookup.get(ticker, "Unknown")
        for ticker in tickers
    ]

    stress_results = calculate_stress_test(
        tickers,
        weights.reindex(tickers),
        sectors,
        selected_scenario,
        portfolio_value
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Portfolio Impact",
        f"{stress_results['Portfolio Impact']:.2%}"
    )

    col2.metric(
        "Estimated Loss",
        f"${abs(stress_results['Estimated Change']):,.2f}"
    )

    col3.metric(
        "Stressed Portfolio Value",
        f"${stress_results['Stressed Value']:,.2f}",
        delta=f"{stress_results['Portfolio Impact']:.2%}"
    )

    stress_holdings = stress_results["Holdings"]

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        stress_value_fig = stress_value_chart(
            stress_results
        )

        st.plotly_chart(
            stress_value_fig,
            use_container_width=True
        )

    with chart_col2:

        stress_contribution_fig = stress_contribution_chart(
            stress_holdings
        )

        st.plotly_chart(
            stress_contribution_fig,
            use_container_width=True
        )

    st.markdown("#### Individual Holding Impact")

    st.dataframe(
        stress_holdings.style.format({
            "Weight": "{:.2%}",
            "Stress Impact": "{:.2%}",
            "Portfolio Contribution": "{:.2%}",
            "Estimated Change": "${:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Stress testing uses hypothetical price shocks "
        "and does not predict future market performance."
    )

    if "Unknown" in sectors:
        st.warning(
            "Some holdings have unknown sector classifications. "
            "Sector-specific stress results may be incomplete."
        )

    st.divider()

    st.markdown("### Stress Scenario Comparison")

    st.caption(
        "Compare portfolio exposure across all "
        "available hypothetical stress scenarios."
    )

    scenario_comparison = compare_stress_scenarios(
        tickers,
        weights.reindex(tickers),
        sectors,
        portfolio_value
    )

    comparison_fig = stress_scenario_comparison_chart(
        scenario_comparison
    )

    st.plotly_chart(
        comparison_fig,
        use_container_width=True
    )

    st.dataframe(
        scenario_comparison.style.format({
            "Portfolio Impact": "{:.2%}",
            "Estimated Loss": "${:,.2f}",
            "Remaining Value": "${:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Portfolio Resilience Analysis")

    worst_scenario = scenario_comparison.iloc[0]
    best_scenario = scenario_comparison.iloc[-1]

    sector_scenarios = scenario_comparison[
        scenario_comparison["Scenario"].isin([
            "Technology Sector Crash",
            "Energy Sector Crash",
            "Financial Sector Crisis"
        ])
    ]

    worst_sector = sector_scenarios.iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Worst-Case Tested Impact",
        f"{worst_scenario['Portfolio Impact']:.2%}",
        help=worst_scenario["Scenario"]
    )

    col2.metric(
        "Least Impacted Scenario",
        f"{best_scenario['Portfolio Impact']:.2%}",
        help=best_scenario["Scenario"]
    )

    col3.metric(
        "Largest Sector Stress Impact",
        f"{worst_sector['Portfolio Impact']:.2%}",
        help=worst_sector["Scenario"]
    )

    st.markdown("#### Resilience Insights")

    st.info(
        f"The largest simulated loss occurs during "
        f"the {worst_scenario['Scenario']} scenario, "
        f"with an estimated portfolio decline of "
        f"{abs(worst_scenario['Portfolio Impact']):.2%}."
    )

    if worst_sector["Portfolio Impact"] < 0:

        st.warning(
            f"Among the tested sector scenarios, "
            f"{worst_sector['Scenario']} produces "
            f"the largest portfolio decline of "
            f"{abs(worst_sector['Portfolio Impact']):.2%}."
        )

    else:

        st.info(
            "The portfolio has no positive allocation "
            "to the sectors affected by the tested "
            "sector-specific scenarios."
        )

    st.caption(
        "Resilience insights are based on the selected "
        "hypothetical shocks, not the probability of "
        "these events or a maximum possible loss."
    )

except Exception as error:

    st.error(
        f"Unable to calculate portfolio stress test: {error}"
    )

st.divider()

# Present generated market insights and dashboard version information.
section_header(
    "Market Insights",
    "Automatically generated observations based on your portfolio analytics."
)

for insight in insights:
    st.info(insight)

st.divider()

st.caption(
    "Portfolio Risk Dashboard v3.7 Beta\n\n"
    "Built with Python • Streamlit • Plotly • Pandas • yfinance"
)