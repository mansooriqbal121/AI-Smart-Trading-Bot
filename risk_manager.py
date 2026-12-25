
from datetime import date


class RiskManager:

    def __init__(self):
        self.today = date.today()
        self.trades_today = 0
        self.daily_pnl_percent = 0.0
        self.consecutive_losses = 0
        self.emergency_stop = False

        self.max_trades = 6
        self.max_daily_loss = 1.5
        self.max_losses = 2

    def reset_daily(self):
        if date.today() != self.today:
            self.today = date.today()
            self.trades_today = 0
            self.daily_pnl_percent = 0.0
            self.consecutive_losses = 0

    def can_trade(self, stop_loss, take_profit):
        self.reset_daily()

        if self.emergency_stop:
            return False

        if self.trades_today >= self.max_trades:
            return False

        if self.daily_pnl_percent <= -self.max_daily_loss:
            return False

        if self.consecutive_losses >= self.max_losses:
            return False

        if stop_loss is None or take_profit is None:
            return False

        if stop_loss <= 0 or take_profit <= 0:
            return False

        return True

    def record_trade(self, pnl_percent):
        self.reset_daily()

        self.trades_today += 1
        self.daily_pnl_percent += pnl_percent

        if pnl_percent < 0:
            self.consecutive_losses += 1
        elif pnl_percent > 0:
            self.consecutive_losses = 0

        if self.daily_pnl_percent <= -self.max_daily_loss:
            self.emergency_stop = True

        if self.consecutive_losses >= self.max_losses:
            self.emergency_stop = True

    def stop_trading(self):
        self.emergency_stop = True

    def get_status(self):
        self.reset_daily()

        return {
            "trades_today": self.trades_today,
            "daily_pnl_percent": round(
                self.daily_pnl_percent, 2
            ),
            "consecutive_losses": self.consecutive_losses,
            "emergency_stop": self.emergency_stop
        }
