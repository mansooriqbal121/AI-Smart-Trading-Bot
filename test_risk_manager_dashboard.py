import unittest

from risk_manager import RiskManager


class TestRiskManagerDashboard(unittest.TestCase):

    def setUp(self):
        self.risk = RiskManager()

    def test_trading_allowed_by_default(self):
        status = self.risk.get_status()

        self.assertTrue(status["trading_allowed"])

    def test_manual_stop_blocks_trading(self):
        self.risk.stop_trading()

        status = self.risk.get_status()

        self.assertFalse(status["trading_allowed"])

    def test_daily_stop_blocks_trading(self):
        self.risk.daily_stop = True

        status = self.risk.get_status()

        self.assertFalse(status["trading_allowed"])

    def test_six_trades_block_new_trading(self):
        self.risk.trades_today = 6

        status = self.risk.get_status()

        self.assertFalse(status["trading_allowed"])

    def test_full_risk_budget_blocks_trading(self):
        self.risk.reserved_risk_percent = 1.5

        status = self.risk.get_status()

        self.assertFalse(status["trading_allowed"])

    def test_two_consecutive_losses_block_trading(self):
        self.risk.consecutive_losses = 2

        status = self.risk.get_status()

        self.assertFalse(status["trading_allowed"])

    def test_partial_risk_budget_allows_trading(self):
        self.risk.reserved_risk_percent = 0.5

        status = self.risk.get_status()

        self.assertTrue(status["trading_allowed"])

    def test_manual_stop_resume_restores_permission(self):
        self.risk.stop_trading()
        self.risk.resume_manual_stop()

        status = self.risk.get_status()

        self.assertTrue(status["trading_allowed"])


if __name__ == "__main__":
    unittest.main()
