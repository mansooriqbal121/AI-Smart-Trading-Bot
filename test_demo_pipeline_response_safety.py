import unittest

from demo_pipeline import DemoTradingPipeline


class FakeSignalEngine:

    def __init__(self, response=None, should_raise=False):
        self.response = response
        self.should_raise = should_raise
        self.calls = 0

    def analyze_market(self, symbol, interval, limit):
        self.calls += 1

        if self.should_raise:
            raise RuntimeError("Simulated signal failure")

        return self.response


class FakeDemoEngine:

    def __init__(
        self,
        price_response=None,
        trade_response=None,
        price_should_raise=False,
        trade_should_raise=False
    ):
        self.price_response = price_response
        self.trade_response = trade_response
        self.price_should_raise = price_should_raise
        self.trade_should_raise = trade_should_raise

        self.price_calls = 0
        self.trade_calls = 0

    def get_market_price(self, symbol):
        self.price_calls += 1

        if self.price_should_raise:
            raise RuntimeError("Simulated price failure")

        return self.price_response

    def start_trade(self, symbol, entry, stop_loss):
        self.trade_calls += 1

        if self.trade_should_raise:
            raise RuntimeError("Simulated trade failure")

        return self.trade_response


class TestDemoPipelineResponseSafety(unittest.TestCase):

    def create_pipeline(
        self,
        signal_response=None,
        price_response=None,
        trade_response=None,
        signal_should_raise=False,
        price_should_raise=False,
        trade_should_raise=False
    ):

        signal_engine = FakeSignalEngine(
            response=signal_response,
            should_raise=signal_should_raise
        )

        demo_engine = FakeDemoEngine(
            price_response=price_response,
            trade_response=trade_response,
            price_should_raise=price_should_raise,
            trade_should_raise=trade_should_raise
        )

        pipeline = DemoTradingPipeline(
            signal_engine=signal_engine,
            demo_engine=demo_engine
        )

        return pipeline, signal_engine, demo_engine

    def test_invalid_signal_responses_are_rejected(self):

        invalid_responses = [
            None,
            [],
            "INVALID",
            {},
            {"status": "FAILED"},
            {"status": "SUCCESS"}
        ]

        for response in invalid_responses:
            with self.subTest(response=response):

                pipeline, signal_engine, demo_engine = (
                    self.create_pipeline(
                        signal_response=response
                    )
                )

                result = pipeline.process(mode="DEMO_AUTO")

                self.assertEqual(result["status"], "ERROR")
                self.assertFalse(result["real_trading"])
                self.assertEqual(demo_engine.price_calls, 0)
                self.assertEqual(demo_engine.trade_calls, 0)

    def test_signal_engine_exception_is_safe(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline(
                signal_should_raise=True
            )
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])
        self.assertEqual(demo_engine.trade_calls, 0)

    def test_invalid_price_responses_are_rejected(self):

        invalid_responses = [
            None,
            [],
            "INVALID",
            {},
            {"status": "FAILED"},
            {"status": "SUCCESS"}
        ]

        for response in invalid_responses:
            with self.subTest(response=response):

                pipeline, signal_engine, demo_engine = (
                    self.create_pipeline(
                        signal_response={
                            "status": "SUCCESS",
                            "signal": "BUY"
                        },
                        price_response=response
                    )
                )

                result = pipeline.process(mode="DEMO_AUTO")

                self.assertEqual(result["status"], "ERROR")
                self.assertFalse(result["real_trading"])
                self.assertEqual(demo_engine.trade_calls, 0)

    def test_price_engine_exception_is_safe(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline(
                signal_response={
                    "status": "SUCCESS",
                    "signal": "BUY"
                },
                price_should_raise=True
            )
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])
        self.assertEqual(demo_engine.trade_calls, 0)

    def test_invalid_trade_responses_are_rejected(self):

        invalid_responses = [
            None,
            [],
            "INVALID"
        ]

        for response in invalid_responses:
            with self.subTest(response=response):

                pipeline, signal_engine, demo_engine = (
                    self.create_pipeline(
                        signal_response={
                            "status": "SUCCESS",
                            "signal": "BUY"
                        },
                        price_response={
                            "status": "SUCCESS",
                            "price": 100
                        },
                        trade_response=response
                    )
                )

                result = pipeline.process(mode="DEMO_AUTO")

                self.assertEqual(result["status"], "ERROR")
                self.assertFalse(result["real_trading"])
                self.assertEqual(demo_engine.trade_calls, 1)

    def test_trade_engine_exception_is_safe(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline(
                signal_response={
                    "status": "SUCCESS",
                    "signal": "BUY"
                },
                price_response={
                    "status": "SUCCESS",
                    "price": 100
                },
                trade_should_raise=True
            )
        )

        result = pipeline.process(mode="DEMO_AUTO")

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_signal_mode_never_requests_market_price(self):

        pipeline, signal_engine, demo_engine = (
            self.create_pipeline(
                signal_response={
                    "status": "SUCCESS",
                    "signal": "BUY"
                }
            )
        )

        result = pipeline.process(mode="SIGNAL")

        self.assertEqual(result["status"], "SIGNAL_ONLY")
        self.assertFalse(result["real_trading"])
        self.assertEqual(demo_engine.price_calls, 0)
        self.assertEqual(demo_engine.trade_calls, 0)


if __name__ == "__main__":
    unittest.main()
