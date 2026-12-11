"""Smoke checks for the shared configuration and command entry points."""

import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from marketlens import jobs
from marketlens.cli import main
from marketlens.settings import load_settings

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = PROJECT_ROOT / "marketlens.toml"


class SettingsTests(unittest.TestCase):
    def test_settings_normalize_symbols_and_resolve_paths(self):
        with TemporaryDirectory() as temp:
            config = Path(temp).resolve() / "test.toml"
            config.write_text(
                """
[universe]
symbols = [" demo "]
[forecast]
horizon_sessions = 4
return_threshold = 0.02
[paths]
database = "data/test.sqlite3"
daily_prices_csv = "data/input.csv"
reports = "reports"
""",
                encoding="utf-8",
            )
            settings = load_settings(config)

        self.assertEqual(settings.symbols, ("DEMO",))
        self.assertEqual(settings.horizon_sessions, 4)
        self.assertEqual(settings.return_threshold, 0.02)
        self.assertEqual(settings.database, config.parent / "data" / "test.sqlite3")

    def test_invalid_configuration_exits_with_a_message(self):
        with TemporaryDirectory() as temp:
            invalid_config = Path(temp) / "bad.toml"
            invalid_config.write_text("[universe\nsymbols = []", encoding="utf-8")
            with redirect_stderr(StringIO()) as stderr, self.assertRaises(SystemExit) as error:
                main(["--config", str(invalid_config), "backtest"])

        self.assertEqual(error.exception.code, 2)
        self.assertIn("could not load", stderr.getvalue())


class CommandTests(unittest.TestCase):
    def test_help_lists_all_jobs(self):
        with redirect_stdout(StringIO()) as stdout, self.assertRaises(SystemExit) as error:
            main(["--help"])

        self.assertEqual(error.exception.code, 0)
        for command in ("ingest-prices", "backtest", "update-sources", "publish-outlook", "refresh-overnight"):
            with self.subTest(command=command):
                self.assertIn(command, stdout.getvalue())

    def test_backtest_dispatches_with_settings(self):
        with patch.object(jobs, "run_backtest") as handler, patch("marketlens.cli.load_dotenv"):
            result = main(["--config", str(CONFIG_FILE), "backtest"])

        self.assertEqual(result, 0)
        handler.assert_called_once_with(load_settings(CONFIG_FILE))

    def test_pending_job_exits_unsuccessfully(self):
        with patch("marketlens.cli.load_dotenv"):
            with redirect_stderr(StringIO()) as stderr, self.assertRaises(SystemExit) as error:
                main(["--config", str(CONFIG_FILE), "backtest"])

        self.assertEqual(error.exception.code, 1)
        self.assertIn("The five-session backtest is pending.", stderr.getvalue())
