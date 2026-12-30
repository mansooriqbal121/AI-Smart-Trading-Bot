import time

from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


def main():

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("AUTOMATIC DEMO MONITORING")
    print("=" * 45)

    signal_engine = MarketSignalEngine()
    demo_engine = DemoTradingEngine(starting_balance=1000)

    symbols = ["BTCUSDT", "ETHUSDT"]

    print("\nReal Trading: False")
    print("Demo monitoring started.")

    try:
        while True:

            print("\nChecking open demo trade...")

            dashboard = demo_engine.get_dashboard()
            open_trade = dashboard["open_trade"]

            if open_trade is not None:

                symbol = open_trade["symbol"]

                price_result = demo_engine.get_market_price(symbol)

                if price_result.get("status") == "SUCCESS":

                    result = demo_engine.monitor_open_trade(
                        price_result["price"]
                    )

                    print("Monitoring Result:", result)

                else:
                    print("Price unavailable. Trade remains open.")

            else:

                for symbol in symbols:

                    print(f"\nChecking {symbol} signal...")

                    signal = signal_engine.analyze_market(
                        symbol=symbol,
                        interval="1h",
                        limit=100
                    )

                    print("Signal:", signal.get("signal"))

                    if (
                        signal.get("status") != "SUCCESS"
                        or signal.get("signal") != "BUY"
                    ):
                        continue

                    price_result = demo_engine.get_market_price(symbol)

                    if price_result.get("status") != "SUCCESS":
                        print("Price unavailable.")
                        continue

                    entry = price_result["price"]

                    result = demo_engine.start_trade(
                        symbol=symbol,
                        entry=entry,
                        stop_loss=entry * 0.99
                    )

                    print("Demo Trade:", result)

                    if result.get("status") == "DEMO_ONLY":
                        break

            print("\nDEMO DASHBOARD")
            print(demo_engine.get_dashboard())

            print("\nNext check in 60 seconds...")
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nDemo monitoring stopped safely.")

    finally:
        print("Real Trading: False")
        print("No real orders were placed.")


if __name__ == "__main__":
    main()
