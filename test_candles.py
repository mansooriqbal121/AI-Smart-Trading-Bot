
import unittest
from unittest.mock import patch

from market_data import BinanceMarketData


class TestBinanceCandles(unittest.TestCase):

    def setUp(self):
        self.market = BinanceMarketData()

    @patch("market_data.urlopen")
    def test_get_candles_success(self, mock_urlopen):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b'[[1000,"100","110","90","105","5",2000]]'

        mock_urlopen.return_value = FakeResponse()

        result = self.market.get_klines("BTCUSDT", "1h", 1)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["candles"][0]["close"], 105.0)
        self.assertFalse(result["trading_enabled"])

    def test_invalid_symbol(self):
        result = self.market.get_klines("BTC-USD")

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_interval(self):
        result = self.market.get_klines("BTCUSDT", "2minutes")

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_limit(self):
        result = self.market.get_klines("BTCUSDT", "1h", 1001)

        self.assertEqual(result["status"], "ERROR")

    @patch("market_data.urlopen")
    def test_connection_error(self, mock_urlopen):
        mock_urlopen.side_effect = TimeoutError()

        result = self.market.get_klines()

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "Market connection failed")


if __name__ == "__main__":
    unittest.main()
