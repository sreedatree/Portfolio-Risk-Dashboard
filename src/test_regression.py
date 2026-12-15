import numpy as np
import pandas as pd
from calculations import (calculate_portfolio_growth, calculate_portfolio_comparison,
                          calculate_sharpe_ratio, align_prices)
from risk_metrics import calculate_risk_metrics
from portfolio_optimization import compare_optimized_portfolios
from health_score import calculate_health_score

idx = pd.bdate_range('2024-01-01', periods=8)
a = pd.DataFrame({'MSFT': [100, 98, 105, 103, 109, 110, 108, 115]}, index=idx)
b = pd.DataFrame({'B': [np.nan, np.nan, 100, 102, 99, 104, 106, np.nan]}, index=idx)
market = b['B']
aligned, benchmark = align_prices(a, market)
growth = calculate_portfolio_growth(a, [1], market_prices=market)
assert growth['portfolio'].index.equals(growth['benchmark'].index)
assert growth['portfolio'].iloc[0] == growth['benchmark'].iloc[0] == 1
assert np.isclose(growth['portfolio'].iloc[-1], 108/105)
table, ga, gb = calculate_portfolio_comparison(a, [1], b, [1], return_growth=True)
assert ga.index.equals(gb.index)
assert ga.iloc[0] == gb.iloc[0] == 1
assert np.isclose(table['Portfolio A'].iloc[0], ga.iloc[-1]-1)
assert np.isclose(table['Portfolio B'].iloc[0], gb.iloc[-1]-1)
metrics = calculate_risk_metrics(aligned, None, None, [1], market_prices=benchmark)
opt = compare_optimized_portfolios(aligned, [1])
assert np.isclose(metrics['Sharpe Ratio'], table['Portfolio A'].iloc[2])
assert np.isclose(metrics['Sharpe Ratio'], opt['Current Portfolio']['Sharpe Ratio'])
assert np.isclose(calculate_sharpe_ratio(.12,.2), .5)
assert calculate_health_score(metrics, {'Technology':1}, [1]) == calculate_health_score(metrics, {'Technology':1,'Energy':0}, [1,0,0])
print('All regression checks passed!')
