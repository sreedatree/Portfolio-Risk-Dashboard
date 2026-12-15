# Live dashboard browser tests

Offline regression checks for the reported bugs run with the existing application dependencies:

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v
```

These checks use synthetic provider responses and Streamlit's AppTest to verify ticker alignment, input callbacks, removal of the last holding, missing price coverage, and comparison recovery without relying on Yahoo availability.

The suite uses Python Playwright to drive the actual Streamlit app with live Yahoo Finance data. It exercises 19 scenarios in separate browser contexts, checks Python exceptions displayed by Streamlit and uncaught browser JavaScript errors, and saves a screenshot, page text, and trace for each scenario. Two checks independently download ticker-aligned reference returns to verify the displayed analytics.

From the repository root, install the test dependency and a browser:

```sh
.venv/bin/python -m pip install -r tests/requirements-e2e.txt
.venv/bin/python -m playwright install chromium
```

Start the app in one terminal:

```sh
.venv/bin/python -m streamlit run src/dashboard.py --server.headless true --server.port 8501
```

Run the suite in another terminal:

```sh
.venv/bin/python -u tests/e2e_dashboard.py
```

To use Chrome already installed on macOS instead of downloading Chromium:

```sh
.venv/bin/python -u tests/e2e_dashboard.py \
  --executable '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
```

Results are written to `test-results/playwright/results.json`. The process exits with status 1 when any check fails. Each run uses fresh browser contexts but shares the running app's server-side Streamlit data cache. Internet access is required, and reference prices may change as Yahoo adjusts historical data. The suite does not mock prices or modify application source.

Run a particular scenario and keep its evidence separate:

```sh
.venv/bin/python -u tests/e2e_dashboard.py --match 'Reset' --output test-results/reset
```

Open a recorded trace:

```sh
.venv/bin/python -m playwright show-trace test-results/playwright/01-default-dashboard-renders-metrics-charts-and-holdings.zip
```

During the initial test session, Playwright was installed outside the project into `/private/tmp/portfolio-playwright-deps`. To reuse that temporary installation while it exists, prefix the test command with `PLAYWRIGHT_PYTHON_PATH=/private/tmp/portfolio-playwright-deps`.

The checks cover browser behavior and selected data correctness, not a complete audit of every financial formula, accessibility requirement, or supported browser.

## Extended exploratory checks

Add `--extended` to include 16 additional scenarios covering invalid-date and zero-weight recovery, rebuilding an empty portfolio, partially invalid comparisons, independent browser sessions, equivalent portfolios in different ticker orders, sector recommendation accuracy, repeated health insights, zero-weight diversification, Sharpe consistency, and later-listed holdings such as ARM. Optimization checks verify allocation constraints and chart agreement, switching to maximum Sharpe without changing manual holdings, optimization comparison metrics, and efficient-frontier rendering and toggling. Rebuilding a single-stock portfolio also checks that the frontier control is replaced by guidance to add another stock.

Run just these additional scenarios with separate evidence:

```sh
PLAYWRIGHT_PYTHON_PATH=/private/tmp/portfolio-playwright-deps \
  .venv/bin/python -u tests/e2e_dashboard.py \
  --url http://127.0.0.1:8503 \
  --executable '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' \
  --extended --match 'Extended:' \
  --output test-results/playwright/extended
```

Omit `PLAYWRIGHT_PYTHON_PATH` when Playwright is installed in the project's virtual environment. Set `--url` to the running server's address.

Chart checks inspect Plotly's decoded rendered traces. Sharpe and optimization checks inspect the actual Arrow dataframes received by the browser over Streamlit's WebSocket; they do not call application calculation functions or replace market data. Default rendering expectations include the optimization allocation chart and both optimization tables, with the efficient frontier initially hidden. These assertions express expected consistent behavior and can fail on existing application defects. See [the November 12 review](../test-results/REVIEW-2026-11-12.md) for findings and feature suggestions and [the retest log](../test-results/RETEST.md) for subsequent runs.
