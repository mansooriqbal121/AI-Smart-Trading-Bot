from signal_engine import MarketSignalEngine


def main():
    print("=" * 40)
    print("AI SMART TRADING BOT")
    print("DEMO MARKET SIGNAL")
    print("=" * 40)

    engine = MarketSignalEngine()

    symbols = ["BTCUSDT", "ETHUSDT"]

    for symbol in symbols:
        print(f"\nChecking {symbol}...")

        result = engine.analyze_market(
            symbol=symbol,
            interval="1h",
            limit=100
        )

        print("Status:", result.get("status"))
        print("Symbol:", result.get("symbol"))
        print("Signal:", result.get("signal"))
        print("Reason:", result.get("reason"))
        print("Mode:", result.get("mode"))
        print("Real Trading:", result.get("trading_enabled"))

    print("\nDemo analysis completed.")
    print("No real trade was placed.")


if __name__ == "__main__":
    main()
