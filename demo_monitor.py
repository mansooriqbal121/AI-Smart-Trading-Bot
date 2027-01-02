import math

from demo_engine import DemoTradingEngine


MAX_PRICE_VALUE = 1e100


def is_valid_price(value):
    """Validate a market price without unsafe numeric conversion."""

    if isinstance(value, bool):
        return False

    if not isinstance(value, (int, float)):
        return False

    try:
        return (
            value > 0
            and abs(value) <= MAX_PRICE_VALUE
            and math.isfinite(value)
        )
    except (OverflowError, TypeError, ValueError):
        return False


def monitor_once(demo_engine):
    """
    Safely monitor one open DEMO trade.
    Never places real orders.
    """

    try:
        dashboard = demo_engine.get_dashboard()
    except Exception:
        return {
            "status": "ERROR",
            "message": "Could not read demo dashboard",
            "real_trading": False
        }

    if not isinstance(dashboard, dict):
        return {
            "status": "ERROR",
            "message": "Invalid dashboard",
            "real_trading": False
        }

    if dashboard.get("mode") != "DEMO":
        return {
            "status": "BLOCKED",
            "message": "Demo mode required",
            "real_trading": False
        }

    open_trade = dashboard.get("open_trade")

    if open_trade is None:
        return {
            "status": "NO_OPEN_TRADE",
            "message": "No open demo trade",
            "real_trading": False
        }

    if not isinstance(open_trade, dict):
        return {
            "status": "ERROR",
            "message": "Invalid open trade",
            "real_trading": False
        }

    symbol = open_trade.get("symbol")

    if not isinstance(symbol, str) or not symbol.strip():
        return {
            "status": "ERROR",
            "message": "Invalid trade symbol",
            "real_trading": False
        }

    try:
        price_result = demo_engine.get_market_price(symbol)
    except Exception:
        return {
            "status": "ERROR",
            "message": "Could not retrieve market price",
            "real_trading": False
        }

    if not isinstance(price_result, dict):
        return {
            "status": "ERROR",
            "message": "Invalid market price response",
            "real_trading": False
        }

    if price_result.get("status") != "SUCCESS":
        return {
            "status": "ERROR",
            "message": "Market price unavailable",
            "real_trading": False
        }

    current_price = price_result.get("price")

    if not is_valid_price(current_price):
        return {
            "status": "ERROR",
            "message": "Invalid market price",
            "real_trading": False
        }

    try:
        result = demo_engine.monitor_open_trade(current_price)
    except Exception:
        return {
            "status": "ERROR",
            "message": "Could not monitor demo trade",
            "real_trading": False
        }

    if not isinstance(result, dict):
        return {
            "status": "ERROR",
            "message": "Invalid monitoring result",
            "real_trading": False
        }

    result["real_trading"] = False
    return result


def main():

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("DEMO TRADE MONITOR")
    print("=" * 45)

    demo_engine = DemoTradingEngine(starting_balance=1000)

    result = monitor_once(demo_engine)

    print("\nMONITOR RESULT")
    print(result)

    print("\nFINAL DEMO DASHBOARD")
    print(demo_engine.get_dashboard())

    print("\nReal Trading: False")
    print("No real orders were placed.")


if __name__ == "__main__":
    main()
