import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

import demo_runner

from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def __init__(self):
        self.analyzed_symbols = []

    def analyze_market(self, symbol, interval, limit):

        self.analyzed_symbols.append(symbol)

        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Runner full integration test"
        }


class FakeMarketData:

    def __init__(self):
        self.requested_symbols = []

    def get_price(self, symbol):

        self.requested_symbols.append(symbol)

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": 100.0,
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoRunnerPipelineFullIntegration(unittest.TestCase):

    def test_runner_opens_one_demo_trade_and_stops_new_entries(self):

        signal_engine = FakeSignalEngine()

        demo_engine = DemoTradingEngine(
            starting_balance=1000
        )

        market_data = FakeMarketData()
        demo_engine.market_data = market_data

        output = StringIO()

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
                demo_runner.main("DEMO_AUTO")

        self.assertEqual(
            signal_engine.analyzed_symbols,
            ["BTCUSDT"]
        )

        self.assertEqual(
            market_data.requested_symbols,
            ["BTCUSDT"]
        )

        self.assertIsNotNone(
            demo_engine.open_trade
        )

        self.assertEqual(
            demo_engine.open_trade["symbol"],
            "BTCUSDT"
        )

        self.assertEqual(
            demo_engine.open_trade["mode"],
            "DEMO"
        )

        self.assertFalse(
            demo_engine.open_trade["real_trading"]
        )

        self.assertAlmostEqual(
            demo_engine.risk.reserved_risk_percent,
            0.5,
            places=4
        )

        self.assertIn(
            "Demo trade opened. Stopping new entries.",
            output.getvalue()
        )

        self.assertIn(
            "Real Trading: False",
            output.getvalue()
        )

        self.assertEqual(
            len(demo_engine.history),
            0
        )

    def test_runner_does_not_open_multiple_demo_trades(self):

        signal_engine = FakeSignalEngine()

        demo_engine = DemoTradingEngine(
            starting_balance=1000
        )

        market_data = FakeMarketData()
        demo_engine.market_data = market_data

        with patch.object(
            demo_runner,
            "MarketSignalEngine",
            return_value=signal_engine
        ), patch.object(
            demo_runner,
            "DemoTradingEngine",
            return_value=demo_engine
        ):

            with redirect_stdout(StringIO()):
                demo_runner.main("DEMO_AUTO")

        self.assertEqual(
            len(signal_engine.analyzed_symbols),
            1
        )

        self.assertEqual(
            len(market_data.requested_symbols),
            1
        )

        self.assertIsNotNone(
            demo_engine.open_trade
        )

        self.assertFalse(
            demo_engine.open_trade["real_trading"]
        )


if __name__ == "__main__":
    unittest.main()
