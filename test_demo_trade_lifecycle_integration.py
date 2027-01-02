import unittest

from demo_engine import DemoTradingEngine


class TestDemoTradeLifecycleIntegration(unittest.TestCase):

    def create_engine(self):
        return DemoTradingEngine(starting_balance=1000)

    def test_take_profit_completes_demo_trade_lifecycle(self):

        engine = self.create_engine()

        opened = engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(opened["status"], "DEMO_ONLY")
        self.assertEqual(opened["mode"], "DEMO")
        self.assertFalse(opened["real_trading"])

        self.assertIsNotNone(engine.open_trade)
        self.assertGreater(
            engine.risk.reserved_risk_percent,
            0
        )

        dashboard = engine.get_dashboard()

        self.assertEqual(dashboard["mode"], "DEMO")
        self.assertFalse(dashboard["real_trading"])
        self.assertIsNotNone(dashboard["open_trade"])

        closed = engine.monitor_open_trade(102.0)

        self.assertEqual(closed["status"], "CLOSED")
        self.assertEqual(closed["exit_reason"], "TAKE_PROFIT")
        self.assertEqual(closed["exit_price"], 102.0)
        self.assertFalse(closed["real_trading"])

        self.assertIsNone(engine.open_trade)
        self.assertAlmostEqual(engine.balance, 1010.0)

        self.assertEqual(len(engine.history), 1)
        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        final_dashboard = engine.get_dashboard()

        self.assertIsNone(final_dashboard["open_trade"])
        self.assertEqual(len(final_dashboard["trade_history"]), 1)
        self.assertFalse(final_dashboard["real_trading"])

    def test_stop_loss_completes_demo_trade_lifecycle(self):

        engine = self.create_engine()

        opened = engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(opened["status"], "DEMO_ONLY")

        closed = engine.monitor_open_trade(99.0)

        self.assertEqual(closed["status"], "CLOSED")
        self.assertEqual(closed["exit_reason"], "STOP_LOSS")
        self.assertEqual(closed["exit_price"], 99.0)
        self.assertFalse(closed["real_trading"])

        self.assertIsNone(engine.open_trade)
        self.assertAlmostEqual(engine.balance, 995.0)

        self.assertEqual(len(engine.history), 1)
        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        risk_status = engine.risk.get_status()

        self.assertAlmostEqual(
            risk_status["daily_pnl_percent"],
            -0.5
        )

        self.assertFalse(engine.get_dashboard()["real_trading"])


if __name__ == "__main__":
    unittest.main()
