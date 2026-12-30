
import json
import math
import re
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class BinanceMarketData:

    BASE_URL = "https://api.binance.com/api/v3/ticker/price"
    KLINES_URL = "https://api.binance.com/api/v3/klines"

    ALLOWED_INTERVALS = {
        "1m", "3m", "5m", "15m", "30m",
        "1h", "2h", "4h", "6h", "8h", "12h",
        "1d", "3d", "1w", "1M"
    }

    def _request_json(self, url):
        request = Request(
            url,
            headers={"User-Agent": "AI-Smart-Trading-Bot"}
        )
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))

    def get_price(self, symbol="BTCUSDT"):
        symbol = symbol.upper().strip()

        if not re.fullmatch(r"[A-Z0-9]{5,20}", symbol):
            return {
                "status": "ERROR",
                "message": "Invalid symbol"
            }

        url = f"{self.BASE_URL}?symbol={symbol}"

        try:
            data = self._request_json(url)
            price = float(data["price"])

            if not math.isfinite(price) or price <= 0:
                raise ValueError()

            return {
                "status": "SUCCESS",
                "symbol": symbol,
                "price": price,
                "source": "BINANCE_PUBLIC",
                "trading_enabled": False
            }

        except HTTPError as error:
            return {
                "status": "ERROR",
                "message": f"Binance HTTP error: {error.code}"
            }

        except URLError as error:
            return {
                "status": "ERROR",
                "message": f"Connection error: {error.reason}"
            }

        except TimeoutError:
            return {
                "status": "ERROR",
                "message": "Binance connection timed out"
            }

        except (ValueError, KeyError, TypeError, OverflowError):
            return {
                "status": "ERROR",
                "message": "Invalid market response"
            }

    def get_klines(self, symbol="BTCUSDT", interval="1h", limit=100):

        if not isinstance(symbol, str):
            return {
                "status": "ERROR",
                "message": "Invalid symbol"
            }

        symbol = symbol.upper().strip()

        if not re.fullmatch(r"[A-Z0-9]{5,20}", symbol):
            return {
                "status": "ERROR",
                "message": "Invalid symbol"
            }

        if interval not in self.ALLOWED_INTERVALS:
            return {
                "status": "ERROR",
                "message": "Invalid interval"
            }

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= 1000
        ):
            return {
                "status": "ERROR",
                "message": "Invalid limit"
            }

        url = (
            f"{self.KLINES_URL}?symbol={symbol}"
            f"&interval={interval}&limit={limit}"
        )

        try:
            rows = self._request_json(url)

            if not isinstance(rows, list) or not rows:
                raise ValueError()

            candles = []

            for row in rows:

                if not isinstance(row, list) or len(row) < 7:
                    raise ValueError()

                candle = {
                    "open_time": int(row[0]),
                    "open": float(row[1]),
                    "high": float(row[2]),
                    "low": float(row[3]),
                    "close": float(row[4]),
                    "volume": float(row[5]),
                    "close_time": int(row[6])
                }

                prices = [
                    candle["open"],
                    candle["high"],
                    candle["low"],
                    candle["close"],
                    candle["volume"]
                ]

                if (
                    not all(math.isfinite(v) for v in prices)
                    or min(prices[:4]) <= 0
                    or candle["volume"] < 0
                    or candle["high"] < max(
                        candle["open"],
                        candle["close"],
                        candle["low"]
                    )
                    or candle["low"] > min(
                        candle["open"],
                        candle["close"],
                        candle["high"]
                    )
                ):
                    raise ValueError()

                candles.append(candle)

            return {
                "status": "SUCCESS",
                "symbol": symbol,
                "interval": interval,
                "count": len(candles),
                "candles": candles,
                "source": "BINANCE_PUBLIC",
                "trading_enabled": False
            }

        except HTTPError as error:
            return {
                "status": "ERROR",
                "message": f"Binance HTTP error: {error.code}"
            }

        except URLError as error:
            return {
                "status": "ERROR",
                "message": f"Connection error: {error.reason}"
            }

        except TimeoutError:
            return {
                "status": "ERROR",
                "message": "Binance connection timed out"
            }

        except (ValueError, KeyError, TypeError, OverflowError):
            return {
                "status": "ERROR",
                "message": "Invalid market response"
            }
