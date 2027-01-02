import unittest

from demo_engine import DemoTradingEngine
from demo_pipeline import DemoTradingPipeline
from signal_engine import MarketSignalEngine
from strategy import MarketStrategy


class FakeMarketData:

    def __init__(self, response=None, should_raise=False):
        self.response = response
        self.should_raise = should_raise
        self.calls = 0

    def get_klines(self, symbol, interval, limit):
        self.calls += 1

        if self.should_raise:
            raise RuntimeError("Simulated market data failure")

        return self.response


class FakePriceData:

    def __init__(self):
        self.calls = 0

    def get_price(self, symbol):
        self.calls += 1

        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelineMarketDataSafetyIntegration(unittest.TestCase):

    def create_pipeline(self, response=None, should_raise=False):

        market_data = FakeMarketData(
            response=response,
            should_raise=should_raise
        )

        signal_engine = MarketSignalEngine(
            market_data=market_data,
            strategy=MarketStrategy(
                short_period=2,
                long_period=3
            )
        )

        engine = DemoTradingEngine(
            starting_balance=1000
        )

        price_data = FakePriceData()
        engine.market_data = price_data

        pipeline = DemoTradingPipeline(
            signal_engine=signal_engine,
            demo_engine=engine
        )

        return pipeline, engine, market_data, price_data

    def test_empty_candles_block_demo_trade(self):

        pipeline, engine, market_data, price_data = (
            self.create_pipeline({
                "status": "SUCCESS",
                "candles": []
            })
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, 0)
        self.assertFalse(result["real_trading"])

    def test_invalid_market_response_blocks_demo_trade(self):

        pipeline, engine, market_data, price_data = (
            self.create_pipeline({
                "status": "FAILED",
                "candles": []
            })
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, 0)
        self.assertFalse(result["real_trading"])

    def test_market_data_exception_blocks_demo_trade(self):

        pipeline, engine, market_data, price_data = (
            self.create_pipeline(should_raise=True)
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, 0)
        self.assertFalse(result["real_trading"])

    def test_market_data_failure_never_enables_live_trading(self):

        pipeline, engine, market_data, price_data = (
            self.create_pipeline({
                "status": "SUCCESS",
                "candles": []
            })
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertFalse(result["real_trading"])
        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, 0)


if __name__ == "__main__":
    unittest.main()
