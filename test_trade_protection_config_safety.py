import unittest

from trade_protection import TradeProtection


class TestTradeProtectionConfigSafety(unittest.TestCase):

    def test_zero_risk_is_rejected(self):
        protection = TradeProtection(
            risk_per_trade_percent=0
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_negative_risk_is_rejected(self):
        protection = TradeProtection(
            risk_per_trade_percent=-0.5
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_risk_above_one_percent_is_rejected(self):
        protection = TradeProtection(
            risk_per_trade_percent=1.01
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_zero_reward_ratio_is_rejected(self):
        protection = TradeProtection(
            reward_ratio=0
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_negative_reward_ratio_is_rejected(self):
        protection = TradeProtection(
            reward_ratio=-2
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_zero_position_limit_is_rejected(self):
        protection = TradeProtection(
            max_position_percent=0
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_negative_position_limit_is_rejected(self):
        protection = TradeProtection(
            max_position_percent=-10
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_position_limit_above_one_hundred_is_rejected(self):
        protection = TradeProtection(
            max_position_percent=101
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_nan_risk_configuration_is_rejected(self):
        protection = TradeProtection(
            risk_per_trade_percent=float("nan")
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_infinite_reward_ratio_is_rejected(self):
        protection = TradeProtection(
            reward_ratio=float("inf")
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
