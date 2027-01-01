from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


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

    if not isinstance(dashboard, dict):
        print("Dashboard unavailable.")
        return

    open_trade = dashboard.get("open_trade")

    if open_trade is not None:

        if not isinstance(open_trade, dict):
            print("Invalid open trade data.")
            return

        symbol = open_trade.get("symbol")

        if not isinstance(symbol, str) or not symbol.strip():
            print("Invalid trade symbol.")
            return

        try:
            price_result = demo_engine.get_market_price(symbol)

            if not isinstance(price_result, dict):
                print("Invalid market price response.")
                return

            if price_result.get("status") != "SUCCESS":
                print("Market price unavailable.")
                return

            result = demo_engine.monitor_open_trade(
                price_result.get("price")
            )

            print("Monitoring Result:", result)

        except Exception:
            print("Trade monitoring failed safely.")

    else:

        symbols = ["BTCUSDT", "ETHUSDT"]

        for symbol in symbols:

            print(f"\nChecking {symbol}...")

            try:
                signal = signal_engine.analyze_market(
                    symbol=symbol,
                    interval="1h",
                    limit=100
                )

            except Exception:
                print("Market analysis failed safely.")
                continue

            if not isinstance(signal, dict):
                print("Invalid signal response. Skipping.")
                continue

            signal_value = signal.get("signal")
            reason = signal.get("reason", "No reason provided")

            print("Signal:", signal_value)
            print("Reason:", reason)

            if signal.get("status") != "SUCCESS":
                print("Analysis unavailable.")
                continue

            if signal_value not in ("BUY", "SELL", "HOLD"):
                print("Unknown signal. No trade opened.")
                continue

            if mode == "SIGNAL":
                print("Signal Mode: No trade opened.")
                continue

            if signal_value != "BUY":
                print("No BUY signal. No trade opened.")
                continue

            try:
                price_result = demo_engine.get_market_price(symbol)

                if not isinstance(price_result, dict):
                    print("Invalid market price response.")
                    continue

                if price_result.get("status") != "SUCCESS":
                    print("Market price unavailable.")
                    continue

                entry = price_result.get("price")

                result = demo_engine.start_trade(
                    symbol=symbol,
                    entry=entry,
                    stop_loss=entry * 0.99
                )

                print("Demo Trade:", result)

                if result.get("status") == "DEMO_ONLY":
                    break

            except (TypeError, ValueError, KeyError):
                print("Invalid trade data. Trade skipped.")
                continue

            except Exception:
                print("Demo trade failed safely.")
                continue

    print("\nFINAL DEMO DASHBOARD")
    print(demo_engine.get_dashboard())

    print("\nReal Trading: False")
    print("No real orders were placed.")


if __name__ == "__main__":
    main()
