
import unittest
from unittest.mock import patch
from datetime import date

from risk_manager import RiskManager


class FakeDate:
    current_day = date(2026, 12, 31)

    @classmethod
    def today(cls):
        return cls.current_day


class TestRiskManagerSafety(unittest.TestCase):

    def setUp(self):
        self.date_patch = patch(
            "risk_manager.date",
            FakeDate
        )
        self.date_patch.start()
        self.addCleanup(self.date_patch.stop)

        FakeDate.current_day = date(2026, 12, 31)
        self.risk = RiskManager()

    def test_daily_loss_limit_is_one_point_five_percent(self):
        self.assertEqual(
            self.risk.max_daily_loss,
            1.5
        )

    def test_single_trade_limit_is_six(self):
        self.assertEqual(
            self.risk.max_trades,
            6
        )

    def test_two_consecutive_losses_stop_trading(self):
        self.risk.record_trade(-0.5)
        self.risk.record_trade(-0.5)

        self.assertFalse(
            self.risk.can_trade(95, 110)
        )

        self.assertTrue(
            self.risk.daily_stop
        )

    def test_daily_loss_limit_stops_new_trades(self):
        self.risk.record_trade(-0.8)
        self.risk.record_trade(-0.8)

        self.assertFalse(
            self.risk.can_trade(95, 110)
        )

        self.assertTrue(
            self.risk.daily_stop
        )

    def test_profit_resets_consecutive_loss_count(self):
        self.risk.record_trade(-0.3)
        self.risk.record_trade(0.4)

        self.assertEqual(
            self.risk.consecutive_losses,
            0
        )

    def test_manual_stop_blocks_trading(self):
        self.risk.stop_trading()

        self.assertFalse(
            self.risk.can_trade(95, 110)
        )

    def test_new_day_resets_daily_limits(self):
        self.risk.record_trade(-0.5)

        FakeDate.current_day = date(2027, 1, 1)

        self.assertTrue(
            self.risk.can_trade(95, 110)
        )

        self.assertEqual(
            self.risk.trades_today,
            0
        )

        self.assertEqual(
            self.risk.daily_pnl_percent,
            0.0
        )

    def test_invalid_stop_loss_is_rejected(self):
        self.assertFalse(
            self.risk.can_trade(0, 110)
        )

    def test_invalid_take_profit_is_rejected(self):
        self.assertFalse(
            self.risk.can_trade(95, float("inf"))
        )

    def test_seventh_trade_is_blocked(self):
        for _ in range(6):
            self.risk.record_trade(0.1)

        self.assertFalse(
            self.risk.can_trade(95, 110)
        )

    def test_open_trade_risk_is_preserved_after_midnight(self):
        self.risk.reserve_trade_risk(0.5)

        FakeDate.current_day = date(2027, 1, 1)

        status = self.risk.get_status()

        self.assertEqual(
            status["reserved_risk_percent"],
            0.5
        )

        self.assertEqual(
            status["remaining_daily_risk_percent"],
            1.0
        )
if __name__ == "__main__":
    unittest.main()
