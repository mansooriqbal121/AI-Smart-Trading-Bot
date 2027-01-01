import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

import demo_runner


class TestDemoRunnerInputSafety(unittest.TestCase):

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_missing_signal_does_not_open_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.return_value = {
            "status": "SUCCESS",
            "reason": "Signal missing"
        }

        demo_engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        with redirect_stdout(StringIO()):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_invalid_signal_does_not_open_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.return_value = {
            "status": "SUCCESS",
            "signal": "INVALID",
            "reason": "Invalid signal"
        }

        demo_engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        with redirect_stdout(StringIO()):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_lowercase_buy_does_not_open_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.return_value = {
            "status": "SUCCESS",
            "signal": "buy",
            "reason": "Unexpected lowercase signal"
        }

        demo_engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        with redirect_stdout(StringIO()):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
     
    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_malformed_signal_result_does_not_open_trade(
        self, mock_signal_cls, mock_demo_cls
    ):
        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.return_value = None

        demo_engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        output = StringIO()

        with redirect_stdout(output):
            demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()
        self.assertIn("Invalid signal response. Skipping.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
