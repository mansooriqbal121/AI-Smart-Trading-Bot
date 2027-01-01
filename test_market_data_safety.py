import unittest
from unittest.mock import patch

from market_data import BinanceMarketData


class TestMarketDataSafety(unittest.TestCase):

    def setUp(self):
        self.market = BinanceMarketData()

    def valid_row(self):
        return [
            1000, "100", "105", "99",
            "102", "10", 2000
        ]

    def test_invalid_symbol_is_rejected(self):
        result = self.market.get_klines(symbol="BTC-USD")

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_interval_is_rejected(self):
        result = self.market.get_klines(interval="invalid")

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_limits_are_rejected(self):
        invalid_limits = [-1, 0, 1001, True, 1.5, "10"]

        for limit in invalid_limits:
            with self.subTest(limit=limit):
                result = self.market.get_klines(limit=limit)

                self.assertEqual(result["status"], "ERROR")

    def test_valid_candle_data_is_accepted(self):
        with patch.object(
            self.market,
            "_request_json",
            return_value=[self.valid_row()]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["candles"][0]["close"], 102.0)
        self.assertFalse(result["trading_enabled"])

    def test_empty_response_is_rejected(self):
        with patch.object(
            self.market,
            "_request_json",
            return_value=[]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")

    def test_malformed_candle_is_rejected(self):
        with patch.object(
            self.market,
            "_request_json",
            return_value=[[1000, "100"]]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")

    def test_nan_price_is_rejected(self):
        row = self.valid_row()
        row[4] = "nan"

        with patch.object(
            self.market,
            "_request_json",
            return_value=[row]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")

    def test_infinite_volume_is_rejected(self):
        row = self.valid_row()
        row[5] = "inf"

        with patch.object(
            self.market,
            "_request_json",
            return_value=[row]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_high_price_is_rejected(self):
        row = self.valid_row()
        row[2] = "101"

        with patch.object(
            self.market,
            "_request_json",
            return_value=[row]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_low_price_is_rejected(self):
        row = self.valid_row()
        row[3] = "103"

        with patch.object(
            self.market,
            "_request_json",
            return_value=[row]
        ):
            result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
