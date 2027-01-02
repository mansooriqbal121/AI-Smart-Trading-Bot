import unittest

from trade_protection import TradeProtection


class TestTradeProtectionNumericBounds(unittest.TestCase):

    def test_extremely_large_balance_is_handled_safely(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1e100",
            entry_price="100",
            stop_loss="99"
        )

        self.assertIn(
            result["status"],
            ["SUCCESS", "ERROR", "BLOCKED"]
        )

        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])

    def test_extremely_large_entry_price_is_handled_safely(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000",
            entry_price="1e100",
            stop_loss="9.9e99"
        )

        self.assertIn(
            result["status"],
            ["SUCCESS", "ERROR", "BLOCKED"]
        )

    def test_extremely_small_stop_distance_is_handled_safely(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1000",
            entry_price="100",
            stop_loss="99.999999999999999999"
        )

        self.assertIn(
            result["status"],
            ["SUCCESS", "ERROR", "BLOCKED"]
        )

    def test_extremely_small_balance_never_creates_successful_zero_quantity(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1e-100",
            entry_price="100",
            stop_loss="99"
        )

        self.assertNotEqual(result["status"], "SUCCESS")

    def test_extreme_values_never_enable_real_trading(self):
        protection = TradeProtection()

        result = protection.calculate_trade(
            balance="1e100",
            entry_price="1e50",
            stop_loss="9e49"
        )

        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
