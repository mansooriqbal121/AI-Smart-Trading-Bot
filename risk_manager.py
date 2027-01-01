from datetime import date
import math


class RiskManager:

    def __init__(self):
        self.today = date.today()
        self.trades_today = 0
        self.daily_pnl_percent = 0.0
        self.consecutive_losses = 0

        self.reserved_risk_percent = 0.0

        self.manual_stop = False
        self.daily_stop = False

        self.max_trades = 6
        self.max_daily_loss = 1.5
        self.max_losses = 2

    def reset_daily(self):
        current_day = date.today()

        if current_day != self.today:
            self.today = current_day
            self.trades_today = 0
            self.daily_pnl_percent = 0.0
            self.consecutive_losses = 0

            self.daily_stop = False

    def used_daily_risk(self):
        realized_loss = max(
            0.0,
            -self.daily_pnl_percent
        )

        return realized_loss + self.reserved_risk_percent

    def can_trade(
        self,
        stop_loss,
        take_profit,
        planned_risk_percent=0.5
    ):
        self.reset_daily()

        if self.manual_stop or self.daily_stop:
            return False

        if self.trades_today >= self.max_trades:
            return False

        if self.daily_pnl_percent <= -self.max_daily_loss:
            self.daily_stop = True
            return False

        if self.consecutive_losses >= self.max_losses:
            self.daily_stop = True
            return False

        for price in (stop_loss, take_profit):
            if (
                isinstance(price, bool)
                or not isinstance(price, (int, float))
            ):
                return False

            if not math.isfinite(price) or price <= 0:
                return False

        if (
            isinstance(planned_risk_percent, bool)
            or not isinstance(planned_risk_percent, (int, float))
            or not math.isfinite(planned_risk_percent)
            or planned_risk_percent <= 0
        ):
            return False

        if (
            self.used_daily_risk() + planned_risk_percent
            > self.max_daily_loss
        ):
            return False

        return True

    def reserve_trade_risk(self, planned_risk_percent):
        self.reset_daily()

        if (
            isinstance(planned_risk_percent, bool)
            or not isinstance(planned_risk_percent, (int, float))
            or not math.isfinite(planned_risk_percent)
            or planned_risk_percent <= 0
        ):
            raise ValueError("Invalid planned trade risk")

        if self.manual_stop or self.daily_stop:
            raise RuntimeError("Trading is stopped")

        if self.trades_today >= self.max_trades:
            raise RuntimeError("Daily trade limit reached")

        if (
            self.used_daily_risk() + planned_risk_percent
            > self.max_daily_loss
        ):
            raise RuntimeError("Daily risk budget exceeded")

        self.reserved_risk_percent += planned_risk_percent

    def release_trade_risk(self, planned_risk_percent):
        self.reset_daily()

        if (
            isinstance(planned_risk_percent, bool)
            or not isinstance(planned_risk_percent, (int, float))
            or not math.isfinite(planned_risk_percent)
            or planned_risk_percent <= 0
        ):
            raise ValueError("Invalid reserved trade risk")

        if planned_risk_percent > self.reserved_risk_percent:
            raise ValueError("Cannot release more risk than reserved")

        self.reserved_risk_percent -= planned_risk_percent

        if abs(self.reserved_risk_percent) < 1e-10:
            self.reserved_risk_percent = 0.0

    def record_trade_and_release_risk(
        self,
        pnl_percent,
        planned_risk_percent
    ):
        self.reset_daily()

        if (
            isinstance(pnl_percent, bool)
            or not isinstance(pnl_percent, (int, float))
            or not math.isfinite(pnl_percent)
            or not -100 <= pnl_percent <= 100
        ):
            raise ValueError("Invalid trade result")

        if (
            isinstance(planned_risk_percent, bool)
            or not isinstance(planned_risk_percent, (int, float))
            or not math.isfinite(planned_risk_percent)
            or planned_risk_percent <= 0
        ):
            raise ValueError("Invalid reserved trade risk")

        if planned_risk_percent > self.reserved_risk_percent:
            raise ValueError("Insufficient reserved trade risk")

        if self.trades_today >= self.max_trades:
            raise RuntimeError("Daily trade limit reached")

        new_trades_today = self.trades_today + 1

        new_daily_pnl = (
            self.daily_pnl_percent + pnl_percent
        )

        new_consecutive_losses = self.consecutive_losses

        if pnl_percent < 0:
            new_consecutive_losses += 1
        elif pnl_percent > 0:
            new_consecutive_losses = 0

        new_reserved_risk = (
            self.reserved_risk_percent - planned_risk_percent
        )

        if abs(new_reserved_risk) < 1e-10:
            new_reserved_risk = 0.0

        new_daily_stop = (
            self.daily_stop
            or new_daily_pnl <= -self.max_daily_loss
            or new_consecutive_losses >= self.max_losses
        )

        self.trades_today = new_trades_today
        self.daily_pnl_percent = new_daily_pnl
        self.consecutive_losses = new_consecutive_losses
        self.reserved_risk_percent = new_reserved_risk
        self.daily_stop = new_daily_stop

    def record_trade(self, pnl_percent):
        self.reset_daily()

        if self.manual_stop or self.daily_stop:
            raise RuntimeError("Trading is stopped")

        if (
            isinstance(pnl_percent, bool)
            or not isinstance(pnl_percent, (int, float))
        ):
            raise ValueError("Invalid trade result")

        if not math.isfinite(pnl_percent):
            raise ValueError("Invalid trade result")

        if self.trades_today >= self.max_trades:
            raise RuntimeError("Daily trade limit reached")

        self.trades_today += 1
        self.daily_pnl_percent += pnl_percent

        if pnl_percent < 0:
            self.consecutive_losses += 1
        elif pnl_percent > 0:
            self.consecutive_losses = 0

        if self.daily_pnl_percent <= -self.max_daily_loss:
            self.daily_stop = True

        if self.consecutive_losses >= self.max_losses:
            self.daily_stop = True

    def stop_trading(self):
        self.manual_stop = True

    def resume_manual_stop(self):
        self.manual_stop = False

    def get_status(self):
        self.reset_daily()

        return {
            "trades_today": self.trades_today,
            "daily_pnl_percent": round(
                self.daily_pnl_percent, 2
            ),
            "reserved_risk_percent": round(
                self.reserved_risk_percent, 4
            ),
            "used_daily_risk_percent": round(
                self.used_daily_risk(), 4
            ),
            "remaining_daily_risk_percent": round(
                max(
                    0.0,
                    self.max_daily_loss - self.used_daily_risk()
                ),
                4
            ),
            "max_daily_loss_percent": self.max_daily_loss,
            "consecutive_losses": self.consecutive_losses,
            "manual_stop": self.manual_stop,
            "daily_stop": self.daily_stop,
            "trading_allowed": (
    not self.manual_stop
    and not self.daily_stop
    and self.trades_today < self.max_trades
    and self.used_daily_risk() < self.max_daily_loss
    and self.consecutive_losses < self.max_losses
)
        }
