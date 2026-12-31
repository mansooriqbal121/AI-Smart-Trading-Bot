import unittest
from unittest.mock import patch


import demo_runner


class TestDemoRunnerSafety(unittest.TestCase):

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_invalid_mode_does_not_start_engines(
        self, mock_signal_cls, mock_demo_cls
    ):

        demo_runner.main("LIVE")

        mock_signal_cls.assert_not_called()
        mock_demo_cls.assert_not_called()

    @patch("demo_runner.DemoTradingEngine")
    @patch("demo_runner.MarketSignalEngine")
    def test_sell_signal_does_not_open_buy_trade(
        self, mock_signal_cls, mock_demo_cls
    ):

        signal_engine = mock_signal_cls.return_value
        demo_engine = mock_demo_cls.return_value

        signal_engine.analyze_market.side_effect = [
            {
                "status": "SUCCESS",
                "signal": "SELL",
                "reason": "Downward market signal"
            },
            {
                "status": "SUCCESS",
                "signal": "SELL",
                "reason": "Downward market signal"
            }
        ]

        demo_engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        demo_runner.main("DEMO_AUTO")

        demo_engine.start_trade.assert_not_called()
        demo_engine.get_market_price.assert_not_called()


if __name__ == "__main__":
    unittest.main()
