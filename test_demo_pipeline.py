import unittest

from demo_pipeline import DemoTradingPipeline


class FakeSignalEngine:

    def __init__(self, signal="BUY"):
        self.signal = signal
        self.calls = 0

    def analyze_market(self, symbol, interval, limit):
        self.calls += 1

        return {
            "status": "SUCCESS",
            "signal": self.signal,
            "reason": "Test signal"
        }


class FakeDemoEngine:

    def __init__(self, price=100.0):
        self.price = price
        self.price_calls = 0
        self.trade_calls = 0
        self.last_trade = None

    def get_market_price(self, symbol):
        self.price_calls += 1

        return {
            "status": "SUCCESS",
            "price": self.price
        }

    def start_trade(self, symbol, entry, stop_loss):
        self.trade_calls += 1

        self.last_trade = {
            "symbol": symbol,
            "entry": entry,
            "stop_loss": stop_loss
        }

        return {
            "status": "DEMO_ONLY",
            "message": "Protected simulated trade created",
            "real_trading": False
        }


class TestDemoTradingPipeline(unittest.TestCase):

    def setUp(self):
        self.signal_engine = FakeSignalEngine()
        self.demo_engine = FakeDemoEngine()

        self.pipeline = DemoTradingPipeline(
            signal_engine=self.signal_engine,
            demo_engine=self.demo_engine
        )

    def test_signal_mode_does_not_open_trade(self):

        result = self.pipeline.process(mode="SIGNAL")

        self.assertEqual(result["status"], "SIGNAL_ONLY")
        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(self.demo_engine.price_calls, 0)
        self.assertEqual(self.demo_engine.trade_calls, 0)
        self.assertFalse(result["real_trading"])

    def test_demo_auto_buy_opens_demo_trade(self):

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(self.demo_engine.price_calls, 1)
        self.assertEqual(self.demo_engine.trade_calls, 1)
        self.assertFalse(result["real_trading"])

    def test_demo_auto_sell_does_not_open_trade(self):

        self.signal_engine.signal = "SELL"

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(self.demo_engine.price_calls, 0)
        self.assertEqual(self.demo_engine.trade_calls, 0)

    def test_demo_auto_hold_does_not_open_trade(self):

        self.signal_engine.signal = "HOLD"

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(self.demo_engine.price_calls, 0)
        self.assertEqual(self.demo_engine.trade_calls, 0)

    def test_invalid_mode_is_rejected(self):

        result = self.pipeline.process(mode="LIVE")

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.demo_engine.trade_calls, 0)

    def test_invalid_symbol_is_rejected(self):

        result = self.pipeline.process(symbol=" ")

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.signal_engine.calls, 0)

    def test_invalid_price_is_rejected(self):

        self.demo_engine.price = float("nan")

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.demo_engine.trade_calls, 0)

    def test_invalid_signal_is_rejected(self):

        self.signal_engine.signal = "UNKNOWN"

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.demo_engine.trade_calls, 0)

    def test_trade_exception_is_handled_safely(self):

        def failing_trade(symbol, entry, stop_loss):
            raise RuntimeError("Test failure")

        self.demo_engine.start_trade = failing_trade

        result = self.pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_pipeline_uses_validated_symbol(self):

        result = self.pipeline.process(
            symbol=" btcusdt ",
            mode="SIGNAL"
        )

        self.assertEqual(result["symbol"], "BTCUSDT")


if __name__ == "__main__":
    unittest.main()
