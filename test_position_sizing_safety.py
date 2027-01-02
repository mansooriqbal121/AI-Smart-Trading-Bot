import unittest

from trade_protection import TradeProtection


class TestPositionSizingSafety(unittest.TestCase):

    def test_position_value_never_exceeds_balance_limit(self):
        protection = TradeProtection(
            risk_per_trade_percent=1.0,
            max_position_percent=50.0
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertLessEqual(result["position_value"], 500)

    def test_position_size_is_limited_by_risk(self):
        protection = TradeProtection(
            risk_per_trade_percent=0.5,
            max_position_percent=100
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertLessEqual(result["risk_amount"], 5.0)

    def test_very_small_stop_distance_is_capped_by_balance(self):
        protection = TradeProtection(
            risk_per_trade_percent=0.5,
            max_position_percent=20
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99.999
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertLessEqual(result["position_value"], 200)

    def test_zero_stop_loss_is_rejected(self):
        result = TradeProtection().calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=0
        )

        self.assertEqual(result["status"], "ERROR")

    def test_negative_stop_loss_is_rejected(self):
        result = TradeProtection().calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=-1
        )

        self.assertEqual(result["status"], "ERROR")

    def test_infinite_entry_price_is_rejected(self):
        result = TradeProtection().calculate_trade(
            balance=1000,
            entry_price=float("inf"),
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_nan_stop_loss_is_rejected(self):
        result = TradeProtection().calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=float("nan")
        )

        self.assertEqual(result["status"], "ERROR")

    def test_trade_result_remains_demo_only(self):
        result = TradeProtection().calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
