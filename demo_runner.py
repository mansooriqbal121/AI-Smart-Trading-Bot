from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


# Safe default mode.
# Change to "DEMO_AUTO" only when you want Demo Auto Mode.
RUN_MODE = "SIGNAL"

VALID_MODES = ("SIGNAL", "DEMO_AUTO")


def main(mode=RUN_MODE):

    if mode not in VALID_MODES:
        print("Invalid mode. Use SIGNAL or DEMO_AUTO.")
        return

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("PROTECTED DEMO TRADING RUNNER")
    print("=" * 45)

    print("Selected Mode:", mode)
    print("Real Trading: False")

    signal_engine = MarketSignalEngine()
    demo_engine = DemoTradingEngine(starting_balance=1000)

    dashboard = demo_engine.get_dashboard()
    open_trade = dashboard.get("open_trade")

    if open_trade is not None:

        symbol = open_trade["symbol"]
        price_result = demo_engine.get_market_price(symbol)

        if price_result.get("status") == "SUCCESS":

            result = demo_engine.monitor_open_trade(
                price_result["price"]
            )

            print("Monitoring Result:", result)

        else:
            print("Market price unavailable.")

    else:

        symbols = ["BTCUSDT", "ETHUSDT"]

        for symbol in symbols:

            print(f"\nChecking {symbol}...")

            signal = signal_engine.analyze_market(
                symbol=symbol,
                interval="1h",
                limit=100
            )

            print("Signal:", signal.get("signal"))
            print("Reason:", signal.get("reason", "No reason provided"))

            if signal.get("status") != "SUCCESS":
                print("Analysis unavailable.")
                continue

            if mode == "SIGNAL":
                print("Signal Mode: No trade opened.")
                continue

            if signal.get("signal") != "BUY":
                print("No BUY signal. No trade opened.")
                continue

            price_result = demo_engine.get_market_price(symbol)

            if price_result.get("status") != "SUCCESS":
                print("Market price unavailable.")
                continue

            entry = price_result["price"]

            result = demo_engine.start_trade(
                symbol=symbol,
                entry=entry,
                stop_loss=entry * 0.99
            )

            print("Demo Trade:", result)
            break

    print("\nFINAL DEMO DASHBOARD")
    print(demo_engine.get_dashboard())

    print("\nReal Trading: False")
    print("No real orders were placed.")


if __name__ == "__main__":
    main()
