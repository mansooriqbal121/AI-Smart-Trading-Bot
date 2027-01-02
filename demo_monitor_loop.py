
import math
import time

from demo_monitor import monitor_once


MAX_CYCLES_LIMIT = 100
MAX_INTERVAL_SECONDS = 60


def run_monitor_loop(
    demo_engine,
    max_cycles=5,
    interval_seconds=2
):
    """
    Run a limited and safe DEMO monitoring loop.
    Never places real orders.
    """

    if (
        isinstance(max_cycles, bool)
        or not isinstance(max_cycles, int)
        or max_cycles <= 0
        or max_cycles > MAX_CYCLES_LIMIT
    ):
        return {
            "status": "ERROR",
            "message": "Monitoring cycle limit must be between 1 and 100",
            "cycles_completed": 0,
            "real_trading": False
        }

    if (
        isinstance(interval_seconds, bool)
        or not isinstance(interval_seconds, (int, float))
    ):
        return {
            "status": "ERROR",
            "message": "Invalid monitoring interval",
            "cycles_completed": 0,
            "real_trading": False
        }

    try:
        valid_interval = (
            math.isfinite(interval_seconds)
            and 0 <= interval_seconds <= MAX_INTERVAL_SECONDS
        )
    except (OverflowError, TypeError, ValueError):
        valid_interval = False

    if not valid_interval:
        return {
            "status": "ERROR",
            "message": "Monitoring interval must be between 0 and 60 seconds",
            "cycles_completed": 0,
            "real_trading": False
        }

    allowed_statuses = {
        "MONITORING",
        "CLOSED",
        "ERROR",
        "BLOCKED",
        "NO_OPEN_TRADE"
    }

    terminal_statuses = {
        "CLOSED",
        "ERROR",
        "BLOCKED",
        "NO_OPEN_TRADE"
    }

    results = []

    for cycle in range(max_cycles):

        try:
            result = monitor_once(demo_engine)
        except Exception:
            result = {
                "status": "ERROR",
                "message": "Unexpected monitoring error",
                "real_trading": False
            }

        if not isinstance(result, dict):
            result = {
                "status": "ERROR",
                "message": "Invalid monitoring response",
                "real_trading": False
            }

        status = result.get("status")

        if (
            not isinstance(status, str)
            or status not in allowed_statuses
        ):
            result = {
                "status": "ERROR",
                "message": "Unknown monitoring status",
                "real_trading": False
            }

        result["real_trading"] = False
        results.append(result)

        if result.get("status") in terminal_statuses:
            break

        if cycle < max_cycles - 1:
            try:
                time.sleep(interval_seconds)
            except Exception:
                return {
                    "status": "ERROR",
                    "message": "Monitoring wait interrupted",
                    "cycles_completed": len(results),
                    "results": results,
                    "real_trading": False
                }

    return {
        "status": "COMPLETED",
        "cycles_completed": len(results),
        "results": results,
        "real_trading": False
    }


if __name__ == "__main__":

    from demo_engine import DemoTradingEngine

    print("=" * 45)
    print("AI SMART TRADING BOT")
    print("CONTINUOUS DEMO MONITOR")
    print("=" * 45)

    engine = DemoTradingEngine(starting_balance=1000)

    result = run_monitor_loop(
        demo_engine=engine,
        max_cycles=5,
        interval_seconds=2
    )

    print("\nMONITOR LOOP RESULT")
    print(result)

    print("\nReal Trading: False")
    print("No real orders were placed.")
