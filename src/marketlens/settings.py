"""Load project settings and resolve paths relative to the configuration file."""

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    symbols: tuple[str, ...]
    horizon_sessions: int
    return_threshold: float
    database: Path
    daily_prices_csv: Path
    reports: Path


def load_settings(config_file: Path) -> Settings:
    config_file = config_file.resolve()
    with config_file.open("rb") as handle:
        config = tomllib.load(handle)

    symbols = config["universe"]["symbols"]
    if not isinstance(symbols, list) or not symbols:
        raise ValueError("universe.symbols must be a nonempty list of symbols")
    if any(not isinstance(symbol, str) or not symbol.strip() for symbol in symbols):
        raise ValueError("universe.symbols must contain nonempty strings")
    normalized_symbols = tuple(symbol.strip().upper() for symbol in symbols)
    if len(set(normalized_symbols)) != len(normalized_symbols):
        raise ValueError("universe.symbols must not contain duplicates")

    horizon = config["forecast"]["horizon_sessions"]
    if type(horizon) is not int or horizon < 1:
        raise ValueError("forecast.horizon_sessions must be a positive integer")

    threshold = config["forecast"]["return_threshold"]
    if type(threshold) not in (float, int) or not 0 < threshold < 1:
        raise ValueError("forecast.return_threshold must be a decimal between 0 and 1")

    paths = config["paths"]
    return Settings(
        symbols=normalized_symbols,
        horizon_sessions=horizon,
        return_threshold=float(threshold),
        database=config_file.parent / paths["database"],
        daily_prices_csv=config_file.parent / paths["daily_prices_csv"],
        reports=config_file.parent / paths["reports"],
    )
