import unittest

from demo_engine import DemoTradingEngine


class TestDemoEngineConsecutiveLossProtectionIntegration(unittest.TestCase):

    def create_engine(self):
        return DemoTradingEngine(starting_balance=1000)

    def open_trade(self, engine):
        return engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

    def test_two_consecutive_losses_block_third_trade(self):

        engine = self.create_engine()

        first = self.open_trade(engine)

        self.assertEqual(first["status"], "DEMO_ONLY")
        self.assertFalse(first["real_trading"])

        first_close = engine.monitor_open_trade(99.0)

        self.assertEqual(first_close["status"], "CLOSED")
        self.assertEqual(first_close["exit_reason"], "STOP_LOSS")

        self.assertEqual(engine.risk.consecutive_losses, 1)
        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        second = self.open_trade(engine)

        self.assertEqual(second["status"], "DEMO_ONLY")

        second_close = engine.monitor_open_trade(99.0)

        self.assertEqual(second_close["status"], "CLOSED")
        self.assertEqual(second_close["exit_reason"], "STOP_LOSS")

        self.assertEqual(engine.risk.consecutive_losses, 2)
        self.assertTrue(engine.risk.daily_stop)

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        third = self.open_trade(engine)

        self.assertEqual(third["status"], "BLOCKED")
        self.assertFalse(third["real_trading"])
        self.assertIsNone(engine.open_trade)

        dashboard = engine.get_dashboard()

        self.assertEqual(dashboard["risk_status"]["trades_today"], 2)
        self.assertEqual(len(dashboard["trade_history"]), 2)
        self.assertFalse(dashboard["real_trading"])

    def test_profitable_trade_resets_consecutive_losses(self):

        engine = self.create_engine()

        first = self.open_trade(engine)

        self.assertEqual(first["status"], "DEMO_ONLY")

        first_close = engine.monitor_open_trade(99.0)

        self.assertEqual(first_close["status"], "CLOSED")
        self.assertEqual(engine.risk.consecutive_losses, 1)

        second = self.open_trade(engine)

        self.assertEqual(second["status"], "DEMO_ONLY")

        second_close = engine.monitor_open_trade(102.0)

        self.assertEqual(second_close["status"], "CLOSED")
        self.assertEqual(second_close["exit_reason"], "TAKE_PROFIT")

        self.assertEqual(engine.risk.consecutive_losses, 0)
        self.assertFalse(engine.risk.daily_stop)

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        third = self.open_trade(engine)

        self.assertEqual(third["status"], "DEMO_ONLY")
        self.assertFalse(third["real_trading"])

        self.assertIsNotNone(engine.open_trade)

    def test_dashboard_reports_demo_safety_after_losses(self):

        engine = self.create_engine()

        self.open_trade(engine)
        engine.monitor_open_trade(99.0)

        dashboard = engine.get_dashboard()

        self.assertEqual(dashboard["mode"], "DEMO")
        self.assertFalse(dashboard["real_trading"])

        self.assertEqual(
            dashboard["risk_status"]["consecutive_losses"],
            1
        )

        self.assertAlmostEqual(
            dashboard["risk_status"]["reserved_risk_percent"],
            0.0
        )


if __name__ == "__main__":
    unittest.main()
