import unittest
from unittest.mock import patch, MagicMock
from contextlib import redirect_stdout
from io import StringIO

import demo_runner


class TestDemoRunnerIntegration(unittest.TestCase):

    def run_runner(self, mode=None, results=None):
        output = StringIO()

        signal_engine = MagicMock()
        demo_engine = MagicMock()
        demo_engine.get_dashboard.return_value = {
            "balance": 1000,
            "open_trades": 0
        }

        pipeline = MagicMock()

        if results is None:
            results = [
                {
                    "status": "SIGNAL_ONLY",
                    "signal": "HOLD",
                    "message": "Signal checked"
                },
                {
                    "status": "SIGNAL_ONLY",
                    "signal": "BUY",
                    "message": "Signal checked"
                }
            ]

        pipeline.process.side_effect = results

        with patch.object(
            demo_runner,
            "MarketSignalEngine",
            return_value=signal_engine
        ), patch.object(
            demo_runner,
            "DemoTradingEngine",
            return_value=demo_engine
        ), patch.object(
            demo_runner,
            "DemoTradingPipeline",
            return_value=pipeline
        ):
            with redirect_stdout(output):
                if mode is None:
                    demo_runner.main()
                else:
                    demo_runner.main(mode)

        return output.getvalue(), pipeline, demo_engine

    def test_default_mode_is_signal(self):
        output, pipeline, demo_engine = self.run_runner()

        self.assertIn("Selected Mode: SIGNAL", output)
        self.assertEqual(pipeline.process.call_count, 2)
        self.assertIn("Signal Mode: No trade opened.", output)
        self.assertIn("Real Trading: False", output)
        self.assertIn("No real orders were placed.", output)
        demo_engine.start_trade.assert_not_called()

    def test_invalid_mode_stops_runner(self):
        output, pipeline, demo_engine = self.run_runner(
            mode="LIVE"
        )

        self.assertIn("Invalid mode. No trade opened.", output)
        pipeline.process.assert_not_called()
        demo_engine.get_dashboard.assert_not_called()

    def test_demo_auto_stops_after_trade_opens(self):
        results = [
            {
                "status": "DEMO_ONLY",
                "signal": "BUY",
                "message": "Demo trade opened",
                "trade": {"symbol": "BTCUSDT"}
            },
            {
                "status": "SIGNAL_ONLY",
                "signal": "HOLD",
                "message": "Should not be processed"
            }
        ]

        output, pipeline, demo_engine = self.run_runner(
            mode="DEMO_AUTO",
            results=results
        )

        self.assertEqual(pipeline.process.call_count, 1)
        self.assertIn("Demo trade opened. Stopping new entries.", output)
        self.assertIn("No real orders were placed.", output)
        demo_engine.get_dashboard.assert_called_once()

    def test_risk_block_stops_runner(self):
        results = [
            {
                "status": "BLOCKED",
                "signal": "BUY",
                "message": "Risk protection active"
            },
            {
                "status": "SIGNAL_ONLY",
                "signal": "HOLD",
                "message": "Should not be processed"
            }
        ]

        output, pipeline, demo_engine = self.run_runner(
            mode="DEMO_AUTO",
            results=results
        )

        self.assertEqual(pipeline.process.call_count, 1)
        self.assertIn("Risk protection blocked trading.", output)
        self.assertIn("Real Trading: False", output)
        demo_engine.get_dashboard.assert_called_once()

    def test_invalid_signal_response_is_skipped(self):
        results = [
            {
                "status": "ERROR",
                "signal": None,
                "message": "Invalid signal response"
            },
            {
                "status": "SIGNAL_ONLY",
                "signal": "HOLD",
                "message": "Second symbol checked"
            }
        ]

        output, pipeline, demo_engine = self.run_runner(
            mode="SIGNAL",
            results=results
        )

        self.assertEqual(pipeline.process.call_count, 2)
        self.assertIn("Invalid signal response. Skipping.", output)
        self.assertIn("Checking: ETHUSDT", output)


if __name__ == "__main__":
    unittest.main()
