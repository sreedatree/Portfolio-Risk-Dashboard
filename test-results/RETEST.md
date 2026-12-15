# Full dashboard retest

Date: November 10, 2026, America/New_York. Run started at approximately 4:23 PM EST.

**Result: 19/19 live browser scenarios and 11/11 offline regression tests passed.**

This was a fresh run against the current application source using a newly started Streamlit server at `http://127.0.0.1:8502`. Each browser scenario used a separate browser context. Browser checks used headless Google Chrome through Playwright, live Yahoo Finance prices, and independently downloaded reference returns; no application functions or market data were mocked in the browser suite. Offline tests used synthetic provider responses and Streamlit AppTest.

Versions: Streamlit 1.50.0, pandas 2.3.3, yfinance 1.2.0. Desktop viewport: 1440 × 1000; mobile viewport: 390 × 844. Historical checks use January 1, 2022 through January 1, 2025 (exclusive end date).

Displayed Python exceptions: **0**. Uncaught browser JavaScript errors: **0**.

The live dashboard showed NVDA as best performer and JNJ as worst performer. The 100% MSFT allocation matched independently downloaded MSFT returns. No application source changes were needed during this retest.

## Browser results

| Step | Scenario | Result | Duration |
| --- | --- | --- | --- |
| 1 | Default dashboard renders metrics charts and holdings | PASS | 8.76s |
| 2 | Best and worst performer labels match ticker-aligned prices | PASS | 3.42s |
| 3 | Invalid date range shows validation | PASS | 5.14s |
| 4 | Equal start and end years are rejected | PASS | 5.80s |
| 5 | Valid date change recalculates portfolio metrics | PASS | 5.03s |
| 6 | Empty stock input leaves portfolio usable | PASS | 5.45s |
| 7 | Duplicate ticker trims spaces and ignores case | PASS | 4.85s |
| 8 | Invalid ticker is rejected without a crash | PASS | 7.53s |
| 9 | Adding a valid ticker updates holdings and clears input | PASS | 7.22s |
| 10 | Removing a holding updates the dashboard | PASS | 8.34s |
| 11 | Changing weights normalizes allocation and recalculates metrics | PASS | 5.44s |
| 12 | All zero weights show validation instead of invalid metrics | PASS | 9.33s |
| 13 | Reset restores default holdings and equal allocations | PASS | 6.64s |
| 14 | Portfolio B accepts another valid portfolio | PASS | 4.38s |
| 15 | Blank Portfolio B safely hides comparison | PASS | 3.53s |
| 16 | Invalid Portfolio B gives a friendly validation message | PASS | 5.14s |
| 17 | Duplicate Portfolio B tickers are handled safely | PASS | 4.66s |
| 18 | A 100 percent MSFT allocation matches MSFT actual returns | PASS | 12.28s |
| 19 | Mobile viewport renders without horizontal page overflow | PASS | 5.25s |

## Evidence and reproduction

- [Machine-readable browser results](playwright/retest-2026-11-10-162346/results.json)
- [Independent reference returns](playwright/retest-2026-11-10-162346/reference-returns.json)
- [Offline regression log](playwright/retest-2026-11-10-162346/offline-regressions.log)
- [Test commands and setup](../tests/README.md)

Screenshots, page text, and Playwright traces for all 19 scenarios are saved beside the JSON results under `test-results/playwright/retest-2026-11-10-162346/`. Generated evidence is ignored by Git. The baseline report and prior verification artifacts were preserved.

The checks cover the main dashboard workflows and the reported defects. They are not a complete audit of all financial formulas, accessibility, browser engines, or data-provider outages. Historical data can change when Yahoo adjusts prices.


## December 15, 2026 — optimization and frontier retest

**Final result: 29/35 Playwright scenarios passed; six previously reported analytics/content checks failed.** All 19 standard browser scenarios passed. All four new optimization checks passed, verifying allocation constraints and chart agreement, maximum-Sharpe strategy switching without changing manual allocations, optimization comparison objectives and headline consistency, and efficient-frontier rendering and toggling. The frontier rendered 2,000 simulated portfolios plus an optimized boundary and portfolio markers. Rebuilding a single-stock portfolio also confirmed that the frontier control is replaced by guidance to add another stock.

The six remaining failures reproduce the [November 12 findings](REVIEW-2026-11-12.md):

- Energy concentration incorrectly produces a Technology recommendation.
- Health insights repeat under multiple recommendations.
- Zero-weight holdings inflate the diversification assessment.
- Portfolio A's headline Sharpe is 1.04, while its A/B comparison value is approximately 1.1373.
- Portfolio A and a later-listed Portfolio B can use different historical windows.
- Adding a later-listed holding can leave the SPY benchmark covering a longer period than the portfolio.

Displayed Python exceptions: **0**. Uncaught browser JavaScript errors: **0** in the final scenario results.

This run used Playwright 1.60.0 and installed headless Google Chrome against a separate Streamlit server on port 8503, with live Yahoo Finance data and independent reference returns. Desktop and mobile viewports were 1440 × 1000 and 390 × 844. The analysis period remained January 1, 2022 through January 1, 2025, exclusive of the end date. Application code was not changed by this test task. The source was based on commit `20ca3433b5378520f65e7001948bc2eb752468b0`; the footer changed externally from v3.1 to v3.7 during testing, so the completion check now accepts version changes. Other concurrent workspace changes were preserved.

The test suite's chart/table expectations were updated for the new optimization sections. Initial new-test failures came from Streamlit's accessible dropdown name and visually hidden checkbox input; the affected checks were corrected to use the selected-value label and visible checkbox label, then all four optimization scenarios were rerun successfully. The final totals use the first 31 scenarios from the full run and the four verified optimization reruns, excluding superseded harness failures. No offline test run is claimed for this date.

- [Combined final results](playwright/2026-12-15/results.json)
- [Full initial run](playwright/2026-12-15/full/results.json)
- [Verified optimization rerun](playwright/2026-12-15/optimization-verified/results.json)
- [Independent reference returns](playwright/2026-12-15/full/reference-returns.json)
- [Comparison table delivered to the browser](playwright/2026-12-15/full/comparison-table.json)
- [Updated run instructions](../tests/README.md)

Screenshots, page text, and Playwright traces are saved beside each run's JSON. Raw artifacts remain local and ignored by Git. The checks cover Chromium workflows and selected analytics consistency; they do not constitute a complete financial-formula or cross-browser audit.


## December 15, 2026 — verification after the six fixes

**Result: 35/35 Playwright scenarios passed in one fresh full run.** All six previously failing checks now pass: actual sector names in concentration recommendations, nonduplicated health insights, diversification based on funded holdings, consistent headline/comparison Sharpe ratios, a common Portfolio A/B window for later-listed stocks, and aligned portfolio/SPY periods. Standard editing, validation, recovery, independent browser sessions, mobile layout, and all four optimization/frontier checks also passed.

The existing test suite ran unchanged with `--extended` against the updated application on a fresh local Streamlit server at port 8503, using headless Google Chrome and live Yahoo Finance responses. No application functions or prices were mocked. The default period remained January 1, 2022 through January 1, 2025, with an exclusive end date. The comparison table now reports Portfolio A's Sharpe as approximately 1.0363, consistent with the rounded headline of 1.04.

Displayed Python exceptions: **0**. Uncaught browser JavaScript errors: **0**. Screenshot/text capture failures: **0**. Application source hashes before and after the run matched. This verification task did not change application code or test assertions.

The focused offline script `src/test_regression.py` also passed. It verifies shared usable price dates, equal initial valuations, comparison/growth consistency, shared Sharpe calculations across analytics and optimization, and zero-weight diversification handling. This is separate from the older 11-test offline suite, which was not rerun in this session.

- [Full results: 35 passing scenarios](playwright/2026-12-15/retest-after-fixes/results.json)
- [Offline regression log](playwright/2026-12-15/retest-after-fixes/regression.log)
- [Comparison table received by the browser](playwright/2026-12-15/retest-after-fixes/comparison-table.json)
- [Corrected Energy recommendation screenshot](playwright/2026-12-15/retest-after-fixes/26-extended-concentration-recommendation-names-the-actual-sector.png)
- [Source hashes before](playwright/2026-12-15/retest-after-fixes/source-before.json) and [after](playwright/2026-12-15/retest-after-fixes/source-after.json)

Screenshots, page text, and traces for every scenario are saved beside the results JSON. This run verifies the covered Chromium workflows and selected analytics consistency; it is not a complete audit of every financial formula or browser engine. Prior failing-run evidence is preserved above.
