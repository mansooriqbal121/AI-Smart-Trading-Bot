from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


def main():

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("PROTECTED DEMO TRADING RUNNER")
    print("=" * 45)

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

            if signal.get("status") != "SUCCESS":
                continue

            if signal.get("signal") != "BUY":
                print("No BUY signal.")
                continue

            price_result = demo_engine.get_market_price(symbol)

            if price_result.get("status") != "SUCCESS":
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
