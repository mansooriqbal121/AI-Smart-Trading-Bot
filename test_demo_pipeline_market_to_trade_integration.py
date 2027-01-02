import unittest

from demo_engine import DemoTradingEngine
from demo_pipeline import DemoTradingPipeline
from signal_engine import MarketSignalEngine
from strategy import MarketStrategy


class FakeCandleMarketData:

    def __init__(self, closes):
        self.closes = closes

    def get_klines(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "interval": interval,
            "candles": [
                {"close": value}
                for value in self.closes
            ]
        }


class FakePriceMarketData:

    def __init__(self):
        self.calls = []

    def get_price(self, symbol):
        self.calls.append(symbol)

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": 100.0,
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoPipelineMarketToTradeIntegration(unittest.TestCase):

    def create_pipeline(self, closes):

        candle_data = FakeCandleMarketData(closes)

        signal_engine = MarketSignalEngine(
            market_data=candle_data,
            strategy=MarketStrategy(
                short_period=2,
                long_period=3
            )
        )

        demo_engine = DemoTradingEngine(
            starting_balance=1000
        )

        price_data = FakePriceMarketData()
        demo_engine.market_data = price_data

        pipeline = DemoTradingPipeline(
            signal_engine=signal_engine,
            demo_engine=demo_engine
        )

        return pipeline, demo_engine, price_data

    def test_real_strategy_buy_signal_opens_demo_trade(self):

        pipeline, engine, price_data = self.create_pipeline(
            [1, 1, 1, 2]
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertEqual(result["signal"], "BUY")

        self.assertIsNotNone(engine.open_trade)

        self.assertEqual(
            engine.open_trade["symbol"],
            "BTCUSDT"
        )

        self.assertFalse(
            engine.open_trade["real_trading"]
        )

        self.assertEqual(
            price_data.calls,
            ["BTCUSDT"]
        )

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.5,
            places=4
        )

        self.assertFalse(result["real_trading"])

    def test_real_strategy_sell_signal_does_not_open_trade(self):

        pipeline, engine, price_data = self.create_pipeline(
            [1, 2, 1, 1]
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(result["signal"], "SELL")

        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, [])
        self.assertFalse(result["real_trading"])

    def test_real_strategy_hold_signal_does_not_open_trade(self):

        pipeline, engine, price_data = self.create_pipeline(
            [5, 5, 5, 5]
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertEqual(result["signal"], "HOLD")

        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, [])
        self.assertFalse(result["real_trading"])

    def test_signal_mode_never_opens_demo_trade(self):

        pipeline, engine, price_data = self.create_pipeline(
            [1, 1, 1, 2]
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="SIGNAL"
        )

        self.assertEqual(result["status"], "SIGNAL_ONLY")
        self.assertEqual(result["signal"], "BUY")

        self.assertIsNone(engine.open_trade)
        self.assertEqual(price_data.calls, [])
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
