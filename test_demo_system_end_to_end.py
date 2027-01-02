import unittest
from unittest.mock import patch, MagicMock
from contextlib import redirect_stdout
from io import StringIO

import demo_runner


class FakeSignalEngine:

    def __init__(self, signals):
        self.signals = signals
        self.calls = []

    def analyze_market(self, symbol, interval, limit):
        self.calls.append(symbol)

        return {
            "status": "SUCCESS",
            "signal": self.signals.get(symbol, "HOLD"),
            "reason": "Test signal"
        }


class FakeDemoEngine:

    def __init__(self):
        self.price_calls = []
        self.trade_calls = []

    def get_market_price(self, symbol):
        self.price_calls.append(symbol)

        return {
            "status": "SUCCESS",
            "price": 100.0
        }

    def start_trade(self, symbol, entry, stop_loss):
        self.trade_calls.append({
            "symbol": symbol,
            "entry": entry,
            "stop_loss": stop_loss
        })

        return {
            "status": "DEMO_ONLY",
            "message": "Demo trade opened",
            "real_trading": False
        }

    def get_dashboard(self):
        return {
            "balance": 1000,
            "open_trades": len(self.trade_calls)
        }


class TestDemoSystemEndToEnd(unittest.TestCase):

    def run_system(self, mode, signals):

        output = StringIO()

        signal_engine = FakeSignalEngine(signals)
        demo_engine = FakeDemoEngine()

        with patch.object(
            demo_runner,
            "MarketSignalEngine",
            return_value=signal_engine
        ), patch.object(
            demo_runner,
            "DemoTradingEngine",
            return_value=demo_engine
        ):
            with redirect_stdout(output):
                demo_runner.main(mode)

        return (
            output.getvalue(),
            signal_engine,
            demo_engine
        )

    def test_signal_mode_never_opens_trade(self):

        output, signal_engine, demo_engine = self.run_system(
            "SIGNAL",
            {
                "BTCUSDT": "BUY",
                "ETHUSDT": "SELL"
            }
        )

        self.assertEqual(len(signal_engine.calls), 2)
        self.assertEqual(len(demo_engine.price_calls), 0)
        self.assertEqual(len(demo_engine.trade_calls), 0)

        self.assertIn("Selected Mode: SIGNAL", output)
        self.assertIn("Real Trading: False", output)
        self.assertIn("No real orders were placed.", output)

    def test_demo_auto_opens_only_buy_demo_trade(self):

        output, signal_engine, demo_engine = self.run_system(
            "DEMO_AUTO",
            {
                "BTCUSDT": "BUY",
                "ETHUSDT": "BUY"
            }
        )

        self.assertEqual(len(signal_engine.calls), 1)
        self.assertEqual(len(demo_engine.price_calls), 1)
        self.assertEqual(len(demo_engine.trade_calls), 1)

        self.assertEqual(
            demo_engine.trade_calls[0]["symbol"],
            "BTCUSDT"
        )

        self.assertIn(
            "Demo trade opened. Stopping new entries.",
            output
        )

        self.assertIn("Real Trading: False", output)
        self.assertIn("No real orders were placed.", output)

    def test_sell_and_hold_never_open_demo_trade(self):

        output, signal_engine, demo_engine = self.run_system(
            "DEMO_AUTO",
            {
                "BTCUSDT": "SELL",
                "ETHUSDT": "HOLD"
            }
        )

        self.assertEqual(len(signal_engine.calls), 2)
        self.assertEqual(len(demo_engine.price_calls), 0)
        self.assertEqual(len(demo_engine.trade_calls), 0)

        self.assertIn("Real Trading: False", output)
        self.assertIn("No real orders were placed.", output)


if __name__ == "__main__":
    unittest.main()
