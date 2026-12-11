"""Workflow entry points for interactive and scheduled execution."""

from marketlens.settings import Settings


def ingest_prices(settings: Settings) -> None:
    """Validate and store regular-session daily bars and corporate actions."""
    raise NotImplementedError("Daily price ingestion is pending.")


def run_backtest(settings: Settings) -> None:
    """Compare forecasts on shared evaluation dates and export the results."""
    raise NotImplementedError("The five-session backtest is pending.")


def update_sources(settings: Settings) -> None:
    """Ingest timestamped news, filings, and earnings releases."""
    raise NotImplementedError("News and filing ingestion is pending.")


def publish_outlook(settings: Settings) -> None:
    """Publish one outlook per stock and resolve forecasts whose horizon ended."""
    raise NotImplementedError("After-close outlook publishing is pending.")


def refresh_overnight(settings: Settings) -> None:
    """Refresh overnight quotes and record the session, timestamp, and delay."""
    raise NotImplementedError("The overnight quote refresh is pending.")
