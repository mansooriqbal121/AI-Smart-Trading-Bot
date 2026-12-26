
import unittest
from unittest.mock import patch, MagicMock
import json

from market_data import BinanceMarketData


class TestBinanceMarketData(unittest.TestCase):

    def setUp(self):
        self.market = BinanceMarketData()

    def test_default_symbol(self):
        with patch("market_data.urlopen") as mock_urlopen:
            response = MagicMock()
            response.read.return_value = json.dumps(
                {"price": "90000.50"}
            ).encode("utf-8")

            mock_urlopen.return_value.__enter__.return_value = response

            result = self.market.get_price()

            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["symbol"], "BTCUSDT")
            self.assertEqual(result["price"], 90000.50)
            self.assertFalse(result["trading_enabled"])

    def test_custom_symbol(self):
        with patch("market_data.urlopen") as mock_urlopen:
            response = MagicMock()
            response.read.return_value = json.dumps(
                {"price": "2500"}
            ).encode("utf-8")

            mock_urlopen.return_value.__enter__.return_value = response

            result = self.market.get_price("ETHUSDT")

            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["symbol"], "ETHUSDT")

    def test_invalid_symbol(self):
        result = self.market.get_price("BTC-USD")

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "Invalid symbol")

    def test_symbol_is_normalized(self):
        with patch("market_data.urlopen") as mock_urlopen:
            response = MagicMock()
            response.read.return_value = json.dumps(
                {"price": "100"}
            ).encode("utf-8")

            mock_urlopen.return_value.__enter__.return_value = response

            result = self.market.get_price(" btcusdt ")

            self.assertEqual(result["symbol"], "BTCUSDT")

    def test_connection_error(self):
        with patch(
            "market_data.urlopen",
            side_effect=TimeoutError
        ):
            result = self.market.get_price()

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "Market connection failed")

    def test_invalid_market_response(self):
        with patch("market_data.urlopen") as mock_urlopen:
            response = MagicMock()
            response.read.return_value = b'{"wrong": "data"}'

            mock_urlopen.return_value.__enter__.return_value = response

            result = self.market.get_price()

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "Invalid market response")


if __name__ == "__main__":
    unittest.main()
