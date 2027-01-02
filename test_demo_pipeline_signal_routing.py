
import unittest

from demo_pipeline import DemoTradingPipeline


class FakeSignalEngine:

    def __init__(self, signal):
        self.signal = signal
        self.calls = []

    def analyze_market(self, symbol, interval, limit):
        self.calls.append(symbol)

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "signal": self.signal,
            "reason": "Signal routing test"
        }


class FakeDemoEngine:

    def __init__(self):
        self.price_calls = 0
        self.trade_calls = 0

    def get_market_price(self, symbol):
        self.price_calls += 1

        return {
            "status": "SUCCESS",
            "price": 100.0
        }

    def start_trade(self, symbol, entry, stop_loss):
        self.trade_calls += 1

        return {
            "status": "DEMO_ONLY",
            "message": "Protected simulated trade created",
            "real_trading": False
        }


class TestDemoPipelineSignalRouting(unittest.TestCase):

    def create_pipeline(self, signal):

        signal_engine = FakeSignalEngine(signal)
        demo_engine = FakeDemoEngine()

        pipeline = DemoTradingPipeline(
            signal_engine=signal_engine,
            demo_engine=demo_engine
        )

        return pipeline, signal_engine, demo_engine

    def test_buy_signal_opens_demo_trade(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline("BUY")
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(demo_engine.price_calls, 1)
        self.assertEqual(demo_engine.trade_calls, 1)
        self.assertFalse(result["real_trading"])

    def test_sell_signal_does_not_open_trade(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline("SELL")
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(demo_engine.price_calls, 0)
        self.assertEqual(demo_engine.trade_calls, 0)
        self.assertFalse(result["real_trading"])

    def test_hold_signal_does_not_open_trade(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline("HOLD")
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(demo_engine.price_calls, 0)
        self.assertEqual(demo_engine.trade_calls, 0)
        self.assertFalse(result["real_trading"])

    def test_signal_mode_never_opens_trade(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline("BUY")
        )

        result = pipeline.process(mode="SIGNAL")

        self.assertEqual(result["status"], "SIGNAL_ONLY")
        self.assertEqual(demo_engine.price_calls, 0)
        self.assertEqual(demo_engine.trade_calls, 0)
        self.assertFalse(result["real_trading"])

    def test_symbol_is_normalized(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline("HOLD")
        )

        result = pipeline.process(
            symbol=" btcusdt ",
            mode="DEMO_AUTO"
        )

        self.assertEqual(signal_engine.calls, ["BTCUSDT"])
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
