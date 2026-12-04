# BTC-Ω · Update 001 (2026-12-04)

Separate computation layer. The 2026 capsule on the page is unchanged.

- Input: Coin Metrics Community `btc.csv` (PriceUSD, daily close, UTC), 2010-07-18 to 2026-05-23, 5,789 days, 0 missing.
  SHA256 of the snapshot file: `06495ff8e643432e6948b7b4686ce44fc106217287dabdc1b38351d9ddec46c3`
  Source: https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv (raw file not redistributed here).
- Rule: episode = stretch between successive all-time highs on close; Rule A = all episodes >= 50%; Rule B = deepest >= 50% episode per halving epoch.
- Null models: shuffle, GARCH(1,1)-t, declining-volatility (EWMA-scaled shuffled shocks); 5,000 paths each; seed 20261204.
- Run: `python3 analysis.py 5000` next to the snapshot saved as `btc_coinmetrics_snapshot.csv` (needs numpy, pandas, arch).
- Files: `results.json` (all outputs), `episodes.csv` (Rule A episodes, Rule B marked).
