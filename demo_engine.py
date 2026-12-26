
from risk_manager import RiskManager
from market_data import BinanceMarketData


class DemoTradingEngine:

    def __init__(self, starting_balance=1000):
        self.balance = starting_balance
        self.starting_balance = starting_balance
        self.market_data = BinanceMarketData()
        self.risk = RiskManager()
        self.open_trade = None
        self.history = []

    def get_market_price(self, symbol="BTCUSDT"):
        return self.market_data.get_price(symbol)

    def start_trade(self, symbol, entry, stop_loss, take_profit):

        if self.open_trade is not None:
            return {
                "status": "ERROR",
                "message": "Trade already open"
            }

        if not self.risk.can_trade(stop_loss, take_profit):
            return {
                "status": "BLOCKED",
                "message": "Risk limit reached"
            }

        if not all(
            isinstance(x, (int, float)) and not isinstance(x, bool)
            for x in [entry, stop_loss, take_profit]
        ):
            return {
                "status": "ERROR",
                "message": "Invalid prices"
            }

        if not all(x > 0 for x in [entry, stop_loss, take_profit]):
            return {
                "status": "ERROR",
                "message": "Prices must be positive"
            }

        if not isinstance(symbol, str) or not symbol.strip():
            return {
                "status": "ERROR",
                "message": "Invalid symbol"
            }

        self.open_trade = {
            "symbol": symbol.upper().strip(),
            "entry": entry,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "mode": "DEMO"
        }

        return {
            "status": "DEMO_ONLY",
            "message": "Simulated trade created",
            "trade": self.open_trade
        }

    def close_trade(self, account_pnl_percent):

        if self.open_trade is None:
            return {
                "status": "ERROR",
                "message": "No open trade"
            }

        if (
            not isinstance(account_pnl_percent, (int, float))
            or isinstance(account_pnl_percent, bool)
        ):
            return {
                "status": "ERROR",
                "message": "Invalid result"
            }

        if not -100 <= account_pnl_percent <= 100:
            return {
                "status": "ERROR",
                "message": "Invalid PnL"
            }

        pnl = self.balance * account_pnl_percent / 100
        self.balance += pnl

        self.risk.record_trade(account_pnl_percent)

        result = {
            "symbol": self.open_trade["symbol"],
            "pnl_percent": account_pnl_percent,
            "profit_loss": round(pnl, 2),
            "balance": round(self.balance, 2)
        }

        self.history.append(result)
        self.open_trade = None

        return result

    def get_dashboard(self):

        return {
            "mode": "DEMO",
            "real_trading": False,
            "balance": round(self.balance, 2),
            "open_trade": self.open_trade,
            "risk_status": self.risk.get_status(),
            "trade_history": self.history
        }
