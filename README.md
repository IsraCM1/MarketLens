# MarketLens

MarketLens is a beginner-friendly stock outlook app. The prototype will publish an outlook after each regular market close for 10–20 widely followed U.S. stocks. It will estimate the probability of closing up more than 1%, within ±1%, or down more than 1% five trading sessions later. The 1% threshold is provisional.

The [Stock Prediction App Build Plan](https://chatgpt.com/space/page_5fe0590290248191bb2fd67ddbfced7a) defines the five build phases.

## Local setup

Run these commands from the repository root using Python 3.11 or newer. If `python3 --version` reports an older release, use a newer interpreter to create the virtual environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[forecast,dashboard]'
marketlens --help
python -m unittest discover -s tests
python -m streamlit run app.py
```

Edit `marketlens.toml` to change the provisional stock list, forecast parameters, or local paths. Paths are relative to the TOML file. Copy `.env.example` to `.env` alongside that file when a provider requires credentials. Shell environment variables take precedence. Keep local inputs and SQLite data in `data/` and generated backtest exports in `reports/`.

## Program structure

| Build phase | Files to implement |
| --- | --- |
| 1. Data foundation | `data/prices.py`, `data/sessions.py`, `storage/sqlite.py`, and `storage/schema.sql` for historical price ingestion, session validation, corporate actions, and persistence. |
| 2. Price-based forecast | `forecast/` for outcomes, features, and models. `backtest/` for chronological splits, probability scoring, and exports. |
| 3. News and filings | `data/market_context.py` for a separate market and sector experiment. `news/` for timestamped articles, filings, earnings releases, and AI event extraction and summaries. |
| 4. Beginner dashboard | `app.py` starts Streamlit. `dashboard/views.py` and `data/company.py` house stock search, business snapshots, charts, outlooks, sources, and forecast history. |
| 5. Overnight coverage | `overnight/quotes.py` for session-aware quote refreshes and `overnight/before_open.py` for a separately evaluated before-open pilot. |

Package paths in the table are under `src/marketlens/`.

## Job entry points

| Command | Handler in `src/marketlens/jobs.py` |
| --- | --- |
| `marketlens ingest-prices` | `ingest_prices` |
| `marketlens backtest` | `run_backtest` |
| `marketlens update-sources` | `update_sources` |
| `marketlens publish-outlook` | `publish_outlook` |
| `marketlens refresh-overnight` | `refresh_overnight` |

These commands exit with a pending message until their handlers are implemented. A scheduler can call the same commands using `marketlens --config /path/to/marketlens.toml <command>`. When implementing the after-close job, use the exchange calendar so it handles holidays and early closes. Choose the scheduler and overnight refresh schedule when those jobs are ready.

The first milestone is a repeatable baseline and price-and-volume backtest that exports the forecast date, stock symbol, three probabilities, and observed outcome. Start with `ingest_prices` and `run_backtest`. The schema file lists the tables each phase needs. Provider and exchange-calendar source selection remain part of implementation.
