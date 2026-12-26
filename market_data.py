
import json
import re
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class BinanceMarketData:

    BASE_URL = "https://api.binance.com/api/v3/ticker/price"

    def get_price(self, symbol="BTCUSDT"):

        symbol = symbol.upper().strip()

        if not re.fullmatch(r"[A-Z0-9]{5,20}", symbol):
            return {
                "status": "ERROR",
                "message": "Invalid symbol"
            }

        url = f"{self.BASE_URL}?symbol={symbol}"

        request = Request(
            url,
            headers={"User-Agent": "AI-Smart-Trading-Bot"}
        )

        try:
            with urlopen(request, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))

            price = float(data["price"])

            if price <= 0:
                raise ValueError("Invalid market price")

            return {
                "status": "SUCCESS",
                "symbol": symbol,
                "price": price,
                "source": "BINANCE_PUBLIC",
                "trading_enabled": False
            }

        except (HTTPError, URLError, TimeoutError):
            return {
                "status": "ERROR",
                "message": "Market connection failed"
            }

        except (ValueError, KeyError, TypeError):
            return {
                "status": "ERROR",
                "message": "Invalid market response"
            }
