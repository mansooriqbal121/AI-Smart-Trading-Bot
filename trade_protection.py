from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_DOWN,
    localcontext
)


class TradeProtection:

    MAX_INPUT_VALUE = Decimal("1e100")

    def __init__(
        self,
        risk_per_trade_percent=0.5,
        reward_ratio=2.0,
        max_position_percent=100.0
    ):
        self.risk_per_trade_percent = Decimal(
            str(risk_per_trade_percent)
        )
        self.reward_ratio = Decimal(str(reward_ratio))
        self.max_position_percent = Decimal(
            str(max_position_percent)
        )

    def error_result(self, message):
        return {
            "status": "ERROR",
            "message": message,
            "mode": "DEMO",
            "real_trading": False
        }

    def calculate_trade(
        self,
        balance,
        entry_price,
        stop_loss
    ):
        try:
            balance = Decimal(str(balance))
            entry = Decimal(str(entry_price))
            stop = Decimal(str(stop_loss))

            if not all(
                x.is_finite()
                for x in [balance, entry, stop]
            ):
                return self.error_result(
                    "Prices must be finite numbers"
                )

            if any(
                abs(x) > self.MAX_INPUT_VALUE
                for x in [balance, entry, stop]
            ):
                return self.error_result(
                    "Numeric input exceeds safety limit"
                )

            config_values = [
                self.risk_per_trade_percent,
                self.reward_ratio,
                self.max_position_percent
            ]

            if not all(
                x.is_finite() for x in config_values
            ):
                return self.error_result(
                    "Risk configuration must use finite numbers"
                )

            if not (
                Decimal("0")
                < self.risk_per_trade_percent
                <= Decimal("1")
                and self.reward_ratio > 0
                and Decimal("0")
                < self.max_position_percent
                <= Decimal("100")
            ):
                return self.error_result(
                    "Invalid risk configuration"
                )

            if balance <= 0 or entry <= 0 or stop <= 0:
                return self.error_result(
                    "All values must be positive"
                )

            if stop >= entry:
                return {
                    "status": "BLOCKED",
                    "message": (
                        "BUY Stop Loss must be below entry price"
                    ),
                    "mode": "DEMO",
                    "real_trading": False
                }

            with localcontext() as context:
                context.prec = 160

                risk_amount = (
                    balance
                    * self.risk_per_trade_percent
                    / Decimal("100")
                )

                stop_distance = entry - stop

                quantity_by_risk = (
                    risk_amount / stop_distance
                )

                max_position_value = (
                    balance
                    * self.max_position_percent
                    / Decimal("100")
                )

                quantity_by_balance = (
                    max_position_value / entry
                )

                quantity = min(
                    quantity_by_risk,
                    quantity_by_balance
                )

                quantity = quantity.quantize(
                    Decimal("0.00000001"),
                    rounding=ROUND_DOWN
                )

                if quantity <= 0:
                    return {
                        "status": "BLOCKED",
                        "message": (
                            "Calculated position size is too small"
                        ),
                        "mode": "DEMO",
                        "real_trading": False
                    }

                position_value = quantity * entry
                actual_risk = quantity * stop_distance

                take_profit = (
                    entry
                    + stop_distance * self.reward_ratio
                )

                expected_profit = (
                    quantity * (take_profit - entry)
                )

                results = [
                    balance,
                    entry,
                    stop,
                    take_profit,
                    quantity,
                    position_value,
                    actual_risk,
                    expected_profit
                ]

                if not all(x.is_finite() for x in results):
                    return self.error_result(
                        "Calculated result is not finite"
                    )

                return {
                    "status": "SUCCESS",
                    "symbol_side": "BUY",
                    "mode": "DEMO",
                    "real_trading": False,
                    "balance": float(balance),
                    "entry_price": float(entry),
                    "stop_loss": float(stop),
                    "take_profit": float(take_profit),
                    "quantity": float(quantity),
                    "position_value": round(
                        float(position_value), 8
                    ),
                    "risk_amount": round(
                        float(actual_risk), 8
                    ),
                    "risk_percent": round(
                        float(actual_risk / balance * 100),
                        4
                    ),
                    "expected_profit": round(
                        float(expected_profit), 8
                    ),
                    "reward_ratio": float(
                        self.reward_ratio
                    ),
                    "message": (
                        "Demo risk calculation completed"
                    )
                }

        except (
            InvalidOperation,
            ValueError,
            TypeError,
            ArithmeticError,
            OverflowError
        ):
            return self.error_result(
                "Numeric calculation failed safely"
            )
