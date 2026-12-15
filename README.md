# Portfolio Risk Dashboard

An interactive portfolio analytics platform built with **Python**, 
**Streamlit**, **Plotly**, **Pandas**, **NumPy**, **SciPy**, and 
**Yahoo Finance** that helps users analyze portfolio performance, 
risk, diversification, market exposure, and portfolio optimization.

This project simulates features found in professional portfolio 
management platforms while demonstrating software engineering, 
data analysis, quantitative finance, and mathematical optimization.

---

## Project Status

**Current Version:** Version 3.7 (In Development)

Version 3.6 introduces mathematical portfolio optimization,
interactive allocation comparisons, Monte Carlo simulations,
efficient frontier visualization, and optimized portfolio
performance comparisons.

### Development Progress

🟩🟩🟩🟩⬜⬜⬜⬜⬜⬜

**Version 3.6 Progress: 40% Complete**

The portfolio optimization engine has been implemented and 
successfully tested. Dashboard integration and optimization 
visualizations are currently in development.

---

## ✨ Current Features

### Portfolio Builder

- Add and remove stocks interactively
- Live ticker validation
- Dynamic portfolio management
- Adjustable portfolio weights
- Automatic weight normalization
- Live company information
- Live sector lookup
- Custom historical analysis periods

### Portfolio Analytics

- Annual Return
- Annual Volatility
- Sharpe Ratio
- Sortino Ratio
- Portfolio Beta
- Maximum Drawdown
- Historical Value at Risk (95%)
- Correlation Analysis
- Rolling Volatility
- Portfolio Health Score

### Benchmark Analysis

- S&P 500 benchmark integration using SPY
- Historical portfolio performance comparison
- Portfolio outperformance calculations
- Interactive benchmark visualization

### Portfolio Comparison

- Compare two independent stock portfolios
- Compare cumulative portfolio growth
- Compare total returns
- Compare annualized volatility
- Compare Sharpe ratios
- Compare maximum drawdown

### Visualizations

- Portfolio Growth Chart
- S&P 500 Benchmark Chart
- Portfolio Comparison Chart
- Correlation Heatmap
- Sector Allocation Chart
- Rolling Volatility Chart
- Portfolio Risk Profile Chart
- Holdings Performance Table

### Portfolio Insights

- Executive portfolio summary
- Automatic portfolio insights
- Diversification analysis
- Sector exposure analysis
- Risk observations
- Portfolio health recommendations
- Plain-English interpretations of financial risk metrics
- Automated portfolio risk classification

### Portfolio Optimization

- Minimum Volatility optimization
- Maximum Sharpe Ratio optimization
- Annualized covariance matrix calculations
- Constrained mathematical optimization using SciPy
- Long-only portfolio allocations
- Automatic allocation weight calculations
- Allocation constraint validation
- Interactive optimization strategy selection
- Current vs. optimized allocation visualization
- Monte Carlo simulation of 2,000 portfolios
- Mathematically calculated efficient frontier
- Optimized portfolio performance comparisons
- Historical risk-adjusted return analysis

The optimization engine currently operates independently 
of the dashboard. Interactive integration is in development.

---

## Technologies

| Technology | Purpose |
|------------|---------|
| Python | Core application development |
| Streamlit | Interactive dashboard interface |
| Plotly | Interactive financial visualizations |
| Pandas | Financial data processing and analysis |
| NumPy | Numerical and matrix calculations |
| SciPy | Mathematical portfolio optimization |
| yfinance | Historical financial market data |
| Git & GitHub | Version control and project management |

---

## Dashboard

![Portfolio Risk Dashboard](images/dashboard.png)

---

## Development Roadmap

### Version 1.0: Basic Portfolio Analytics

- [x] Historical stock market data retrieval
- [x] Portfolio return calculations
- [x] Basic financial risk metrics
- [x] Interactive financial visualizations

### Version 2.0: Interactive Portfolio Builder

- [x] Dynamic portfolio creation
- [x] Stock ticker validation
- [x] Adjustable portfolio weights
- [x] Automatic weight normalization
- [x] Company and sector information
- [x] Portfolio health scoring
- [x] Executive portfolio summary
- [x] Improved dashboard interface

### Version 3.0: Advanced Portfolio Analytics

- [x] 3.1: S&P 500 Benchmark Integration
- [x] 3.2: Portfolio Comparison
- [x] 3.3: Portfolio Comparison Visualization
- [x] 3.4: Advanced Risk Metrics
- [x] 3.5: Risk Analysis and Interpretations
- [ ] 3.6: Portfolio Optimization (In Development)
- [ ] 3.7: Portfolio Stress Testing
- [ ] 3.8: Report Generation and Data Export
- [ ] 3.9: Final UI Improvements and Testing

### Version 3.6: Portfolio Optimization Progress

- [x] Build mathematical optimization engine
- [x] Test optimization strategies and allocation constraints
- [ ] Dashboard integration and allocation visualization
- [ ] Efficient frontier visualization
- [ ] Current vs. optimized portfolio comparison

### Version 4.0: Official Release

- [ ] Complete code documentation
- [ ] Financial calculation validation
- [ ] Application performance improvements
- [ ] Final bug fixes
- [ ] Updated dashboard screenshots
- [ ] Public application deployment
- [ ] Official GitHub release

---

## Getting Started

### Clone the repository

```bash
git clone https://github.com/sreedatree/Portfolio-Risk-Dashboard.git
cd Portfolio-Risk-Dashboard
```

### Create a virtual environment

```bash
python3 -m venv venv
```

### Activate the virtual environment

macOS/Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Launch the dashboard

```bash
streamlit run src/dashboard.py
```

The application will open in your browser at:

http://localhost:8501

### Test the portfolio optimization engine

```bash
python src/test_optimization.py
```

The test verifies that both optimization strategies produce 
non-negative portfolio weights that sum to 100%.

---

## Project Objectives

- Apply programming concepts to real-world financial problems.
- Develop an interactive, data-driven analytics application.
- Explore quantitative finance and portfolio risk management.
- Implement mathematical optimization algorithms.
- Transform complex financial data into accessible visualizations.
- Demonstrate modular software development and version control.

---

## Disclaimer

This project is intended for educational and analytical purposes 
only. It does not provide financial or investment advice.

All calculations and optimization results are based on historical 
market data. Historical performance does not guarantee future 
results.

---

## Author

Developed by Sreenitya Yalamanchili

GitHub: [sreedatree](https://github.com/sreedatree)