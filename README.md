# gem-strategy-backtester

A modular Python tool to backtest and analyze Global Equities Momentum (GEM) and custom momentum-based quantitative strategies.

See the [architecture guide](docs/ARCHITECTURE.md) for the package layout,
backtest flow, mathematical definitions, caching, and currency conversion.

🚀 **Live demo:** [gem-strategy-backtester.streamlit.app](https://gem-strategy-backtester.streamlit.app)

## How GEM Works

Global Equities Momentum (GEM), developed by Gary Antonacci, is a dual-momentum quantitative model. The classic algorithm follows this step-by-step process:

1. **Define the Asset Palette:** The strategy monitors a predefined set of assets—typically US Equities (e.g., S&P 500), Non-US Equities (e.g., MSCI ACWI ex-US or MSCI EM), and a safe harbor asset like US Aggregate Bonds.
2. **Compare in a Lookback Window:** It evaluates the historical performance of the equity assets over a set timeframe (traditionally a 12-month window, often excluding the last month).
3. **Select the Winner:** For the upcoming rebalancing period, it picks the equity asset that had the best returns (Relative Momentum). To minimize drawdowns it is good to include a safe-heaven asset in the assets.
4. **Repeat Periodically:** This evaluation and execution process is repeated at the end of every rebalancing period (typically every month).

*Note: While this backtester allows you to adapt parameters (asset palettes, lookback windows, ignored months), the classic parameters were mathematically demonstrated by Antonacci to be the most historically effective while maintaining strict operational simplicity.*

## Features

- **Automated Data Pipeline:** Downloads historical market data across multiple asset classes (Equities, Commodities, Real Estate, Bonds and Cash; **Cash (USD)** is plain dollars with 0% return) from Yahoo Finance (yfinance library in Python).
- **Interactive UI:** The sidebar has five sections: **1 · Assets**, **2 · Momentum**, **3 · Rebalancing**, **4 · Backtest period** and **5 · Currency** (USD, EUR, GBP, PLN, CHF, JPY, CAD or AUD: every price is converted daily from the currency it is quoted in with the Yahoo exchange rate, so the results include currency moves: USD for the built-in assets, read from Yahoo for your own tickers, e.g. `SAP.DE` in EUR or `SHEL.L` in pence; a warning appears when it cannot be found and USD is assumed; Cash (USD) moves with the rate). On phones the sidebar opens over the page, the metrics are two per row and the chart legends go under the charts. The chart compares the strategy with each asset held alone; below it are the drawdown and the portfolio composition.
- The main chart keeps strategy colors fixed, emphasizes strategy and benchmark lines over translucent grey non-benchmark assets, hides non-benchmark assets from the legend without hiding their lines, and uses distinct colors for benchmarks and portfolio composition as the asset list grows.
- **Normal or volatility-adjusted momentum:** rank the assets by their return over the window (*Normal*), by that return divided by the volatility of the daily returns over the same window (*Volatility-adjusted*, so a smooth riser beats a wild one), or run *Both* and compare the two strategies (metrics, charts and composition for each). A flat asset such as Cash (USD) scores 0.
- **Exclude top outliers:** an optional toggle in the *Momentum* section. When one asset's score is extremely high compared with the others (say A +1156%, B +854% while C, D and E are around +400%), it is often a blow-off move rather than a trend to follow. With the option on, such assets are skipped at each rebalance and the best of the rest is chosen. An asset counts as an outlier when its *modified z-score* is above the **Outlier threshold** (lower = stronger): `0.6745 × (score − median) / MAD`, where MAD is the median absolute deviation of the scores of the ranked assets. The median and MAD are barely moved by the outliers themselves, so a huge score cannot hide itself. 3.5 is the usual cut-off (in the example above it skips A and B; around 10 skips only A); 2-3 skips more, 5 or more only the most extreme. Only the high side is checked, and each rebalance only uses its own scores (no look-ahead). Nothing is skipped when fewer than 4 assets are ranked, when more than half of the scores are equal, or if it would leave fewer than **N** assets to hold. The assets skipped at the latest rebalance are listed under the metrics (for each strategy when both are shown). Off by default.
- **Custom Strategy Parameters:** Adjust the asset list (**Select all** / **Clear** buttons; any Yahoo Finance symbols can be added in **Add your own tickers**, e.g. `NVDA`, `^GSPC`, `EURUSD=X`; paste or type many at once, separated by spaces, commas, semicolons, `|` or new lines, and the ones that cannot be added are listed while the rest are kept), the lookback window, the ignored months and the rebalancing period (every 1 to 12 months; monthly by default). The first pick is the first rebalance, and the chosen asset is held until the next one. **Hold top N assets** (1 to the number of selected assets) holds the N best in equal weights (1/N) set at each rebalance; between rebalances the weights drift with prices. With N equal to the number of assets, momentum is ignored (an equal-weight portfolio).
  Defaults: MSCI World (DM), Gold, Bonds 7-10Y and Bonds 0-1Y; look back 12 months, ignore the last 1, so momentum is measured over **11 months**. The sidebar shows the window length.
- **Backtest period:** *All available data* (assets join the ranking once they have enough history), *Common period* (default; starts when every selected asset can be ranked) or *Custom* (pick from/to dates). Prices before a custom start are still used for the first signals, and the strategy earns from the first day of the chosen period (a whole year is shown as `1 year`; the backtest begins at the close before it). The duration of the backtest (e.g. `13 years 8 months`) is shown with the results, and a *Data available per asset* table shows when each asset can first be ranked.

## Getting Started

Requires Python 3.x+.

1. **Clone the repository**
```sh
   git clone https://github.com/MichaelL200/gem-strategy-backtester
   cd gem-strategy-backtester
```

2. **Create and activate a virtual environment**

   **Linux / macOS**
   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows (PowerShell)**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1   # CMD: .venv\Scripts\activate.bat
   ```

3. **Install dependencies**
```sh
   pip install -e .
```

4. **Run the app**
```sh
   streamlit run app.py
```

The app opens in your browser at <http://localhost:8501>. If it doesn't, open that address manually. Press `Ctrl+C` in the terminal to stop it.

Run the tests with `pytest`. Check Python lint with Ruff:

```sh
pip install -e ".[lint]"
ruff check .
```

For development and testing dependencies, use:

```sh
pip install -e ".[test]"
```

The exploratory model is available at
[notebooks/exploratory_model.ipynb](notebooks/exploratory_model.ipynb).

## Structure

```
app.py                  # Backward-compatible Streamlit launcher
app/
├── app.py               # Modular Streamlit entry point
└── components/
    ├── charts.py        # Pure Plotly chart builders
    └── sidebar.py       # Shared sidebar and request helpers
src/
├── assets.py             # Built-in assets and ticker parsing
├── data.py               # Yahoo Finance loading, caching, and currencies
├── periods.py            # Backtest period and availability helpers
└── backtest/             # Strategy interface, engine, momentum, and metrics
tests/                   # pytest and Streamlit AppTest coverage
notebooks/               # Exploratory strategy analysis
pyproject.toml            # Package, dependency, and test configuration
```

For implementation details, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

The modules in `src/` are the reusable core of the project. The Streamlit
application imports them directly (`assets`, `data`, `periods`, and
`backtest`); keeping them outside `app/` makes the engine usable from tests,
scripts, and notebooks without Streamlit state.

## UI Theme

The app follows your system's light/dark setting by default. To manually change it, open the ⋮ menu (top right) and select **System**, **Light** or **Dark**.

### 🌙 Dark Mode

| Element | Color |
|---|---|
| **Background** (Charcoal) | ![#0E1117](https://img.shields.io/badge/-0E1117-0E1117?style=for-the-badge) |
| **Panels & Cards** (Dark Slate) | ![#1E232A](https://img.shields.io/badge/-1E232A-1E232A?style=for-the-badge) |
| **Accent & Gains** (Emerald Green) | ![#00C853](https://img.shields.io/badge/-00C853-00C853?style=for-the-badge) |

### ☀️ Light Mode

| Element | Color |
|---|---|
| **Background** (White) | ![#FFFFFF](https://img.shields.io/badge/-FFFFFF-FFFFFF?style=for-the-badge) |
| **Panels & Cards** (Light Gray) | ![#F0F2F6](https://img.shields.io/badge/-F0F2F6-F0F2F6?style=for-the-badge) |
| **Accent & Gains** (Emerald Green) | ![#00A344](https://img.shields.io/badge/-00A344-00A344?style=for-the-badge) |
