from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


def main():

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("PROTECTED DEMO TRADING RUNNER")
    print("=" * 45)

    signal_engine = MarketSignalEngine()
    demo_engine = DemoTradingEngine(starting_balance=1000)

    symbols = ["BTCUSDT", "ETHUSDT"]

    for symbol in symbols:

        print(f"\nChecking {symbol}...")

        signal = signal_engine.analyze_market(
            symbol=symbol,
            interval="1h",
            limit=100
        )

        print("Signal Status:", signal.get("status"))
        print("Signal:", signal.get("signal"))
        print("Reason:", signal.get("reason"))

        if signal.get("status") != "SUCCESS":
            print("Trade skipped: Market data unavailable.")
            continue

        if signal.get("signal") != "BUY":
            print("No BUY signal. No demo trade opened.")
            continue

        price_result = demo_engine.get_market_price(symbol)

        if price_result.get("status") != "SUCCESS":
            print("Trade skipped: Current price unavailable.")
            continue

        entry = price_result["price"]

        stop_loss = entry * 0.99

        result = demo_engine.start_trade(
            symbol=symbol,
            entry=entry,
            stop_loss=stop_loss
        )

        print("Demo Trade Result:", result)

    print("\nFINAL DEMO DASHBOARD")
    print(demo_engine.get_dashboard())

    print("\nReal Trading: False")
    print("No real orders were placed.")


if __name__ == "__main__":
    main()
