
import math

from risk_manager import RiskManager
from market_data import BinanceMarketData
from trade_protection import TradeProtection


class DemoTradingEngine:

    MAX_INPUT_VALUE = 1e100

    def __init__(self, starting_balance=1000):
        self.balance = starting_balance
        self.starting_balance = starting_balance
        self.market_data = BinanceMarketData()
        self.risk = RiskManager()
        self.protection = TradeProtection()
        self.open_trade = None
        self.history = []

    @staticmethod
    def is_valid_number(value):
        if isinstance(value, bool):
            return False

        if not isinstance(value, (int, float)):
            return False

        try:
            return (
                math.isfinite(value)
                and abs(value) <= DemoTradingEngine.MAX_INPUT_VALUE
            )
        except (OverflowError, TypeError, ValueError):
            return False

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
            not self.is_valid_number(entry)
            or not self.is_valid_number(stop_loss)
            or entry <= 0
            or stop_loss <= 0
        ):
            return {
                "status": "BLOCKED",
                "message": "Invalid entry or stop loss price",
                "mode": "DEMO",
                "real_trading": False
            }

        try:
            calculation = self.protection.calculate_trade(
                balance=self.balance,
                entry_price=entry,
                stop_loss=stop_loss
            )
        except Exception:
            return {
                "status": "ERROR",
                "message": "Trade calculation failed safely",
                "mode": "DEMO",
                "real_trading": False
            }

        if not isinstance(calculation, dict):
            return {
                "status": "ERROR",
                "message": "Invalid trade calculation response",
                "mode": "DEMO",
                "real_trading": False
            }

        if calculation.get("status") != "SUCCESS":
            return calculation

        planned_risk = calculation.get("risk_percent")

        if not self.is_valid_number(planned_risk):
            return {
                "status": "BLOCKED",
                "message": "Invalid calculated risk",
                "mode": "DEMO",
                "real_trading": False
            }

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
            not self.is_valid_number(account_pnl_percent)
            or not -100 <= account_pnl_percent <= 100
        ):
            return {
                "status": "ERROR",
                "message": "Invalid trade result"
            }

        trade = self.open_trade

        try:
            pnl = self.balance * account_pnl_percent / 100
            new_balance = self.balance + pnl

            if (
                not self.is_valid_number(pnl)
                or not self.is_valid_number(new_balance)
                or new_balance < 0
            ):
                return {
                    "status": "ERROR",
                    "message": "Invalid balance calculation"
                }

            self.risk.record_trade_and_release_risk(
                account_pnl_percent,
                trade["risk_percent"]
            )

        except (
            RuntimeError,
            ValueError,
            KeyError,
            TypeError,
            ArithmeticError,
            OverflowError
        ):
            return {
                "status": "BLOCKED",
                "message": "Risk manager rejected trade close"
            }

        self.balance = new_balance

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

        if self.open_trade is None:
            return {
                "status": "ERROR",
                "message": "No open trade",
                "mode": "DEMO",
                "real_trading": False
            }

        if (
            not self.is_valid_number(current_price)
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

        try:
            profit_loss = (
                (current_price - trade["entry"])
                * trade["quantity"]
            )

            if not self.is_valid_number(profit_loss):
                return {
                    "status": "ERROR",
                    "message": "Invalid trade calculation",
                    "mode": "DEMO",
                    "real_trading": False
                }

            account_pnl_percent = (
                profit_loss / self.balance
            ) * 100

        except (ArithmeticError, TypeError, ValueError, OverflowError):
            return {
                "status": "ERROR",
                "message": "Trade calculation failed safely",
                "mode": "DEMO",
                "real_trading": False
            }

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
