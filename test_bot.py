import unittest
from datetime import date, timedelta
from unittest.mock import patch

from risk_manager import RiskManager
from demo_engine import DemoTradingEngine


class FakeDate(date):
    current = date(2026, 1, 1)

    @classmethod
    def today(cls):
        return cls.current


class TestTradingBot(unittest.TestCase):

    def setUp(self):
        FakeDate.current = date(2026, 1, 1)

    @patch("risk_manager.date", FakeDate)
    def test_six_trade_limit(self):
        risk = RiskManager()

        for _ in range(6):
            self.assertTrue(risk.can_trade(90, 110))
            risk.record_trade(0.1)

        self.assertFalse(risk.can_trade(90, 110))

    @patch("risk_manager.date", FakeDate)
    def test_seventh_trade_blocked(self):
        risk = RiskManager()

        for _ in range(6):
            risk.record_trade(0.1)

        with self.assertRaises(RuntimeError):
            risk.record_trade(0.1)

    @patch("risk_manager.date", FakeDate)
    def test_daily_loss_limit(self):
        risk = RiskManager()
        risk.record_trade(-1.5)

        self.assertFalse(risk.can_trade(90, 110))

    @patch("risk_manager.date", FakeDate)
    def test_two_consecutive_losses(self):
        risk = RiskManager()
        risk.record_trade(-0.5)
        risk.record_trade(-0.5)

        self.assertFalse(risk.can_trade(90, 110))

    @patch("risk_manager.date", FakeDate)
    def test_new_day_reset(self):
        risk = RiskManager()
        risk.record_trade(0.2)

        FakeDate.current += timedelta(days=1)

        self.assertTrue(risk.can_trade(90, 110))
        self.assertEqual(risk.trades_today, 0)
        self.assertEqual(risk.daily_pnl_percent, 0.0)

    @patch("risk_manager.date", FakeDate)
    def test_manual_stop_persists(self):
        risk = RiskManager()
        risk.stop_trading()

        FakeDate.current += timedelta(days=1)

        self.assertFalse(risk.can_trade(90, 110))

    @patch("risk_manager.date", FakeDate)
    def test_manual_resume(self):
        risk = RiskManager()
        risk.stop_trading()
        risk.resume_manual_stop()

        self.assertTrue(risk.can_trade(90, 110))

    @patch("risk_manager.date", FakeDate)
    def test_stop_loss_required(self):
        risk = RiskManager()

        self.assertFalse(risk.can_trade(None, 110))

    def test_demo_engine(self):
        bot = DemoTradingEngine(1000)
        status = bot.get_dashboard()

        self.assertEqual(status["mode"], "DEMO")
        self.assertFalse(status["real_trading"])

    @patch("risk_manager.date", FakeDate)
    def test_emergency_stop(self):
        risk = RiskManager()
        risk.stop_trading()

        self.assertFalse(risk.can_trade(90, 110))

    def test_nan_trade_result_is_rejected(self):
        risk = RiskManager()

        with self.assertRaises(ValueError):
            risk.record_trade(float("nan"))

        self.assertEqual(risk.trades_today, 0)

    def test_infinite_trade_result_is_rejected(self):
        risk = RiskManager()

        with self.assertRaises(ValueError):
            risk.record_trade(float("inf"))

        self.assertEqual(risk.trades_today, 0)

    def test_cumulative_daily_loss_stops_trading(self):
        risk = RiskManager()

        risk.record_trade(-0.8)
        risk.record_trade(-0.7)

        self.assertFalse(risk.can_trade(90, 110))

    def test_boolean_trade_result_is_rejected(self):
        risk = RiskManager()

        with self.assertRaises(ValueError):
            risk.record_trade(True)

        self.assertEqual(risk.trades_today, 0)

    def test_boolean_risk_prices_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(risk.can_trade(True, 110))
        self.assertFalse(risk.can_trade(90, False))
        self.assertFalse(risk.can_trade(True, False))
        self.assertEqual(risk.trades_today, 0)

    def test_zero_risk_prices_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(risk.can_trade(0, 110))
        self.assertFalse(risk.can_trade(90, 0))

    def test_negative_risk_prices_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(risk.can_trade(-1, 110))
        self.assertFalse(risk.can_trade(90, -1))


if __name__ == "__main__":
    unittest.main()
