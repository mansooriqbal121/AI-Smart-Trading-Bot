import unittest
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout

import demo_runner


class TestDemoRunner(unittest.TestCase):

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_hold_signal_does_not_open_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.return_value = {
            "status": "SUCCESS",
            "signal": "HOLD",
            "reason": "No crossover"
        }

        demo_engine.get_dashboard.return_value = {"mode": "DEMO"}

        output = StringIO()

        with redirect_stdout(output):
            demo_runner.main()

        self.assertEqual(signal_engine.analyze_market.call_count, 2)
        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()

        self.assertIn("Signal Mode: No trade opened.", output.getvalue())
        self.assertIn("Real Trading: False", output.getvalue())

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_buy_signal_opens_demo_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.side_effect = [
            {
                "status": "SUCCESS",
                "signal": "BUY",
                "reason": "Crossed up"
            },
            {
                "status": "SUCCESS",
                "signal": "HOLD",
                "reason": "No crossover"
            }
        ]

        demo_engine.get_market_price.return_value = {
            "status": "SUCCESS",
            "price": 100.0
        }

        demo_engine.start_trade.return_value = {
            "status": "DEMO_ONLY"
        }

        demo_engine.get_dashboard.return_value = {"mode": "DEMO"}

        output = StringIO()

        with redirect_stdout(output):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_called_once_with(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertIn("DEMO_ONLY", output.getvalue())
        self.assertIn("Real Trading: False", output.getvalue())

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_market_signal_error_skips_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.side_effect = [
            {
                "status": "ERROR",
                "signal": "HOLD",
                "reason": "Connection failed"
            },
            {
                "status": "SUCCESS",
                "signal": "HOLD",
                "reason": "No crossover"
            }
        ]

        demo_engine.get_dashboard.return_value = {"mode": "DEMO"}

        with redirect_stdout(StringIO()):
            demo_runner.main()

        demo_engine.get_market_price.assert_not_called()
        demo_engine.start_trade.assert_not_called()

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_price_error_skips_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.side_effect = [
            {
                "status": "SUCCESS",
                "signal": "BUY",
                "reason": "Crossed up"
            },
            {
                "status": "SUCCESS",
                "signal": "HOLD",
                "reason": "No crossover"
            }
        ]

        demo_engine.get_market_price.return_value = {
            "status": "ERROR",
            "message": "Connection failed"
        }

        demo_engine.get_dashboard.return_value = {"mode": "DEMO"}

        with redirect_stdout(StringIO()):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()


if __name__ == "__main__":
    unittest.main()
