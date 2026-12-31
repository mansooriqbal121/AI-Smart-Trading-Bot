import math
from risk_manager import RiskManager
from market_data import BinanceMarketData
from trade_protection import TradeProtection


class DemoTradingEngine:

    def __init__(self, starting_balance=1000):
        self.balance = starting_balance
        self.starting_balance = starting_balance
        self.market_data = BinanceMarketData()
        self.risk = RiskManager()
        self.protection = TradeProtection()
        self.open_trade = None
        self.history = []

    def get_market_price(self, symbol="BTCUSDT"):
        return self.market_data.get_price(symbol)

    def start_trade(self, symbol, entry, stop_loss):

        if self.open_trade is not None:
            return {
                "status": "ERROR",
                "message": "Trade already open",
                "mode": "DEMO",
                "real_trading": False
            }

        if not isinstance(symbol, str) or not symbol.strip():
            return {
                "status": "ERROR",
                "message": "Invalid symbol",
                "mode": "DEMO",
                "real_trading": False
            }
        if (
            isinstance(entry, bool)
            or not isinstance(entry, (int, float))
            or not math.isfinite(entry)
            or entry <= 0
            or isinstance(stop_loss, bool)
            or not isinstance(stop_loss, (int, float))
            or not math.isfinite(stop_loss)
            or stop_loss <= 0
        ):
            return {
                "status": "BLOCKED",
                "message": "Invalid entry or stop loss price",
                "mode": "DEMO",
                "real_trading": False
            }
        calculation = self.protection.calculate_trade(
            balance=self.balance,
            entry_price=entry,
            stop_loss=stop_loss
        )

        if calculation["status"] != "SUCCESS":
            return calculation

        planned_risk = calculation["risk_percent"]

        if not self.risk.can_trade(
            calculation["stop_loss"],
            calculation["take_profit"],
            planned_risk
        ):
            return {
                "status": "BLOCKED",
                "message": "Daily risk limit reached",
                "mode": "DEMO",
                "real_trading": False
            }

        try:
            self.risk.reserve_trade_risk(planned_risk)
        except (RuntimeError, ValueError):
            return {
                "status": "BLOCKED",
                "message": "Could not reserve trade risk",
                "mode": "DEMO",
                "real_trading": False
            }

        self.open_trade = {
            "symbol": symbol.upper().strip(),
            "entry": calculation["entry_price"],
            "stop_loss": calculation["stop_loss"],
            "take_profit": calculation["take_profit"],
            "quantity": calculation["quantity"],
            "position_value": calculation["position_value"],
            "risk_amount": calculation["risk_amount"],
            "risk_percent": planned_risk,
            "mode": "DEMO",
            "real_trading": False
        }

        return {
            "status": "DEMO_ONLY",
            "message": "Protected simulated trade created",
            "trade": self.open_trade,
            "mode": "DEMO",
            "real_trading": False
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

        trade = self.open_trade

        try:
            self.risk.record_trade(account_pnl_percent)
        except (RuntimeError, ValueError):
            return {
                "status": "BLOCKED",
                "message": "Risk manager rejected trade result"
            }

        try:
            self.risk.release_trade_risk(
                trade["risk_percent"]
            )
        except (RuntimeError, ValueError):
            return {
                "status": "ERROR",
                "message": "Could not release reserved trade risk"
            }

        pnl = self.balance * account_pnl_percent / 100
        self.balance += pnl

        result = {
            "symbol": trade["symbol"],
            "pnl_percent": account_pnl_percent,
            "profit_loss": round(pnl, 2),
            "balance": round(self.balance, 2),
            "mode": "DEMO"
        }

        self.history.append(result)
        self.open_trade = None

        return result

    def monitor_open_trade(self, current_price):

        import math

        if self.open_trade is None:
            return {
                "status": "ERROR",
                "message": "No open trade",
                "mode": "DEMO",
                "real_trading": False
            }

        if (
            not isinstance(current_price, (int, float))
            or isinstance(current_price, bool)
            or not math.isfinite(current_price)
            or current_price <= 0
        ):
            return {
                "status": "ERROR",
                "message": "Invalid market price",
                "mode": "DEMO",
                "real_trading": False
            }

        trade = self.open_trade

        if current_price <= trade["stop_loss"]:
            exit_reason = "STOP_LOSS"

        elif current_price >= trade["take_profit"]:
            exit_reason = "TAKE_PROFIT"

        else:
            return {
                "status": "MONITORING",
                "message": "Trade remains open",
                "current_price": current_price,
                "mode": "DEMO",
                "real_trading": False
            }

        profit_loss = (
            (current_price - trade["entry"])
            * trade["quantity"]
        )

        account_pnl_percent = (
            profit_loss / self.balance
        ) * 100

        result = self.close_trade(account_pnl_percent)

        if result.get("status") in ("ERROR", "BLOCKED"):
            return result

        result["status"] = "CLOSED"
        result["exit_price"] = current_price
        result["exit_reason"] = exit_reason
        result["real_trading"] = False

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
