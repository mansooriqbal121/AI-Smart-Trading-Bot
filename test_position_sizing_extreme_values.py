import unittest

from trade_protection import TradeProtection


class TestPositionSizingExtremeValues(unittest.TestCase):

    def test_very_large_balance_does_not_crash(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000000000000",
            entry_price="100",
            stop_loss="99"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])

    def test_very_small_entry_price_does_not_crash(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000",
            entry_price="0.00000001",
            stop_loss="0.000000009"
        )

        self.assertIn(
            result["status"],
            ["SUCCESS", "BLOCKED", "ERROR"]
        )

    def test_extremely_small_stop_distance_is_handled(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000",
            entry_price="100",
            stop_loss="99.99999999"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertLessEqual(result["position_value"], 1000)

    def test_extremely_large_entry_price_does_not_crash(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000",
            entry_price="1000000000000",
            stop_loss="999999999999"
        )

        self.assertIn(
            result["status"],
            ["SUCCESS", "BLOCKED", "ERROR"]
        )

    def test_zero_quantity_is_never_reported_as_success(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="0.000000000001",
            entry_price="100",
            stop_loss="99"
        )

        self.assertNotEqual(result["status"], "SUCCESS")

    def test_demo_mode_remains_enabled_for_large_values(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000000000",
            entry_price="100",
            stop_loss="99"
        )

        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
