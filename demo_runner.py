from demo_engine import DemoTradingEngine
from demo_pipeline import DemoTradingPipeline
from signal_engine import MarketSignalEngine


RUN_MODE = "SIGNAL"

VALID_MODES = ("SIGNAL", "DEMO_AUTO")

SYMBOLS = ("BTCUSDT", "ETHUSDT")


def main(mode=RUN_MODE):

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("CENTRAL DEMO PIPELINE")
    print("=" * 45)

    print("Selected Mode:", mode)
    print("Real Trading: False")

    if mode not in VALID_MODES:
        print("Invalid mode. No trade opened.")
        return

    signal_engine = MarketSignalEngine()
    demo_engine = DemoTradingEngine(starting_balance=1000)

    pipeline = DemoTradingPipeline(
        signal_engine=signal_engine,
        demo_engine=demo_engine
    )

    for symbol in SYMBOLS:

        print("\nChecking:", symbol)

        result = pipeline.process(
            symbol=symbol,
            mode=mode,
            interval="1h",
            limit=100
        )

        status = result.get("status")
        signal = result.get("signal")
        message = result.get("message", "")

        print("Status:", status)
        print("Message:", message)

        if signal:
            print("Signal:", signal)

        if result.get("reason"):
            print("Reason:", result.get("reason"))

        if result.get("trade"):
            print("Trade:", result.get("trade"))

        if mode == "SIGNAL" and status == "SIGNAL_ONLY":
            print("Signal Mode: No trade opened.")

        if status == "ERROR" and "Invalid signal response" in message:
            print("Invalid signal response. Skipping.")

        if status == "DEMO_ONLY":
            print("Demo trade opened. Stopping new entries.")
            break

        if status == "BLOCKED":
            print("Risk protection blocked trading.")
            break

    print("\nFINAL DEMO DASHBOARD")
    print(demo_engine.get_dashboard())

    print("\nReal Trading: False")
    print("No real orders were placed.")


if __name__ == "__main__":
    main()
