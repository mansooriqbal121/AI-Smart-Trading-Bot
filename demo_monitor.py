from demo_engine import DemoTradingEngine


def monitor_once(demo_engine):
    """
    Check one open demo trade using the latest market price.
    This function does not place new trades.
    """

    dashboard = demo_engine.get_dashboard()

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
            "message": "No open demo trade to monitor",
            "real_trading": False
        }

    symbol = open_trade.get("symbol")

    if not isinstance(symbol, str) or not symbol.strip():
        return {
            "status": "ERROR",
            "message": "Invalid trade symbol",
            "real_trading": False
        }

    price_result = demo_engine.get_market_price(symbol)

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

    result = demo_engine.monitor_open_trade(current_price)

    if isinstance(result, dict):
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
