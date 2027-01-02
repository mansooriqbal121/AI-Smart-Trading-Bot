
import unittest
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout

import demo_signal


class FakeSignalEngine:

    def __init__(self):
        self.calls = []

    def analyze_market(self, symbol, interval, limit):
        self.calls.append({
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        })

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "signal": "BUY",
            "reason": "Test demo signal",
            "mode": "DEMO",
            "trading_enabled": False
        }


class TestDemoSignal(unittest.TestCase):

    @patch("demo_signal.MarketSignalEngine")
    def test_main_checks_both_symbols(self, mock_engine):

        fake_engine = FakeSignalEngine()
        mock_engine.return_value = fake_engine

        output = StringIO()

        with redirect_stdout(output):
            demo_signal.main()

        self.assertEqual(len(fake_engine.calls), 2)

        self.assertEqual(
            fake_engine.calls[0]["symbol"],
            "BTCUSDT"
        )

        self.assertEqual(
            fake_engine.calls[1]["symbol"],
            "ETHUSDT"
        )

    @patch("demo_signal.MarketSignalEngine")
    def test_main_uses_demo_mode(self, mock_engine):

        fake_engine = FakeSignalEngine()
        mock_engine.return_value = fake_engine

        with redirect_stdout(StringIO()):
            demo_signal.main()

        for call in fake_engine.calls:
            self.assertEqual(call["interval"], "1h")
            self.assertEqual(call["limit"], 100)

    @patch("demo_signal.MarketSignalEngine")
    def test_main_displays_signal_results(self, mock_engine):

        mock_engine.return_value = FakeSignalEngine()

        output = StringIO()

        with redirect_stdout(output):
            demo_signal.main()

        result = output.getvalue()

        self.assertIn("BTCUSDT", result)
        self.assertIn("ETHUSDT", result)
        self.assertIn("BUY", result)
        self.assertIn("DEMO", result)
        self.assertIn("Demo analysis completed.", result)

    @patch("demo_signal.MarketSignalEngine")
    def test_real_trading_remains_disabled(self, mock_engine):

        mock_engine.return_value = FakeSignalEngine()

        output = StringIO()

        with redirect_stdout(output):
            demo_signal.main()

        result = output.getvalue()

        self.assertEqual(result.count("Real Trading: False"), 2)

        self.assertIn(
            "No real trade was placed.",
            result
        )


if __name__ == "__main__":
    unittest.main()
