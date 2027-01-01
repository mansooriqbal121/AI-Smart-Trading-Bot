import unittest

from risk_manager import RiskManager


class TestAtomicRiskManagerClose(unittest.TestCase):

    def create_risk_manager(self):
        risk = RiskManager()
        risk.reserve_trade_risk(0.5)
        return risk

    def get_state(self, risk):
        return {
            "trades_today": risk.trades_today,
            "daily_pnl_percent": risk.daily_pnl_percent,
            "consecutive_losses": risk.consecutive_losses,
            "reserved_risk_percent": risk.reserved_risk_percent,
            "daily_stop": risk.daily_stop,
        }

    def test_atomic_close_records_and_releases_risk(self):
        risk = self.create_risk_manager()

        risk.record_trade_and_release_risk(-0.25, 0.5)

        self.assertEqual(risk.trades_today, 1)
        self.assertEqual(risk.daily_pnl_percent, -0.25)
        self.assertEqual(risk.consecutive_losses, 1)
        self.assertEqual(risk.reserved_risk_percent, 0.0)

    def test_invalid_pnl_does_not_change_state(self):
        invalid_values = [
            True,
            False,
            "invalid",
            float("nan"),
            float("inf"),
            float("-inf"),
            -101,
            101,
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                risk = self.create_risk_manager()
                before = self.get_state(risk)

                with self.assertRaises(ValueError):
                    risk.record_trade_and_release_risk(value, 0.5)

                self.assertEqual(self.get_state(risk), before)

    def test_invalid_reserved_risk_does_not_change_state(self):
        invalid_values = [
            True,
            False,
            "invalid",
            0,
            -0.5,
            float("nan"),
            float("inf"),
            float("-inf"),
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                risk = self.create_risk_manager()
                before = self.get_state(risk)

                with self.assertRaises(ValueError):
                    risk.record_trade_and_release_risk(0.25, value)

                self.assertEqual(self.get_state(risk), before)

    def test_insufficient_reserved_risk_does_not_change_state(self):
        risk = self.create_risk_manager()
        before = self.get_state(risk)

        with self.assertRaises(ValueError):
            risk.record_trade_and_release_risk(-0.25, 0.75)

        self.assertEqual(self.get_state(risk), before)

    def test_daily_trade_limit_does_not_change_state(self):
        risk = self.create_risk_manager()
        risk.trades_today = risk.max_trades
        before = self.get_state(risk)

        with self.assertRaises(RuntimeError):
            risk.record_trade_and_release_risk(-0.25, 0.5)

        self.assertEqual(self.get_state(risk), before)

    def test_daily_stop_does_not_block_open_trade_close(self):
        risk = self.create_risk_manager()
        risk.daily_stop = True

        risk.record_trade_and_release_risk(-0.25, 0.5)

        self.assertEqual(risk.trades_today, 1)
        self.assertEqual(risk.daily_pnl_percent, -0.25)
        self.assertEqual(risk.reserved_risk_percent, 0.0)
        self.assertTrue(risk.daily_stop)

    def test_remaining_reserved_risk_is_preserved(self):
        risk = RiskManager()
        risk.reserve_trade_risk(0.5)
        risk.reserve_trade_risk(0.4)

        risk.record_trade_and_release_risk(0.25, 0.5)

        self.assertEqual(risk.trades_today, 1)
        self.assertAlmostEqual(risk.reserved_risk_percent, 0.4)


if __name__ == "__main__":
    unittest.main()
