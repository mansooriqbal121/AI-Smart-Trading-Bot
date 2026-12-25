
import unittest

from risk_manager import RiskManager
from demo_engine import DemoTradingEngine


class TestTradingBot(unittest.TestCase):

    def test_six_trade_limit(self):
        risk = RiskManager()

        for _ in range(6):
            self.assertTrue(risk.can_trade(90, 110))
            risk.record_trade(0.1)

        self.assertFalse(risk.can_trade(90, 110))

    def test_stop_loss_required(self):
        risk = RiskManager()

        self.assertFalse(risk.can_trade(None, 110))

    def test_two_consecutive_losses(self):
        risk = RiskManager()

        risk.record_trade(-0.5)
        risk.record_trade(-0.5)

        self.assertFalse(risk.can_trade(90, 110))

    def test_daily_loss_limit(self):
        risk = RiskManager()

        risk.record_trade(-0.8)
        risk.record_trade(-0.8)

        self.assertFalse(risk.can_trade(90, 110))

    def test_demo_engine(self):
        bot = DemoTradingEngine(1000)

        status = bot.get_dashboard()

        self.assertEqual(status["mode"], "DEMO")
        self.assertFalse(status["real_trading"])

    def test_emergency_stop(self):
        risk = RiskManager()

        risk.stop_trading()

        self.assertFalse(risk.can_trade(90, 110))


if __name__ == "__main__":
    unittest.main()
