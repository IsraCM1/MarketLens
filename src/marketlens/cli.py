"""Command-line entry point for MarketLens jobs."""

import argparse
from importlib.metadata import version
from pathlib import Path
from typing import Sequence

from dotenv import load_dotenv

from marketlens import jobs
from marketlens.settings import load_settings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="marketlens",
        description="MarketLens stock outlook tools.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('marketlens')}",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("marketlens.toml"),
        help="Path to the project TOML file (default: marketlens.toml).",
    )
    commands = parser.add_subparsers(dest="command")
    for name, handler in (
        ("ingest-prices", jobs.ingest_prices),
        ("backtest", jobs.run_backtest),
        ("update-sources", jobs.update_sources),
        ("publish-outlook", jobs.publish_outlook),
        ("refresh-overnight", jobs.refresh_overnight),
    ):
        command = commands.add_parser(name, help=handler.__doc__)
        command.set_defaults(handler=handler)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0

    try:
        settings = load_settings(args.config)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(f"could not load {args.config}: {error}")

    load_dotenv(args.config.resolve().with_name(".env"))
    try:
        args.handler(settings)
    except NotImplementedError as error:
        parser.exit(1, f"marketlens: {error}\n")
    return 0
