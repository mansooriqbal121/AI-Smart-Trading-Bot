import unittest
from unittest.mock import Mock, patch

from demo_monitor_loop import run_monitor_loop


class TestDemoMonitorLoop(unittest.TestCase):

    def setUp(self):
        self.engine = Mock()

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_loop_stops_after_max_cycles(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "MONITORING",
            "real_trading": False
        }

        result = run_monitor_loop(
            self.engine,
            max_cycles=3,
            interval_seconds=1
        )

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 3)
        self.assertEqual(mock_monitor.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_loop_stops_when_trade_closes(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {"status": "CLOSED"}

        result = run_monitor_loop(
            self.engine,
            max_cycles=5,
            interval_seconds=1
        )

        self.assertEqual(result["cycles_completed"], 1)
        self.assertEqual(mock_monitor.call_count, 1)
        mock_sleep.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_loop_stops_on_error(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {"status": "ERROR"}

        result = run_monitor_loop(self.engine)

        self.assertEqual(result["cycles_completed"], 1)
        self.assertEqual(result["results"][0]["status"], "ERROR")
        mock_sleep.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_loop_stops_when_blocked(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {"status": "BLOCKED"}

        result = run_monitor_loop(self.engine)

        self.assertEqual(result["cycles_completed"], 1)
        mock_sleep.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_loop_stops_without_open_trade(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "NO_OPEN_TRADE"
        }

        result = run_monitor_loop(self.engine)

        self.assertEqual(result["cycles_completed"], 1)
        mock_sleep.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.monitor_once")
    def test_invalid_cycle_limits(self, mock_monitor):

        invalid_values = [0, -1, 1.5, True]

        for value in invalid_values:
            with self.subTest(value=value):
                result = run_monitor_loop(
                    self.engine,
                    max_cycles=value
                )

                self.assertEqual(result["status"], "ERROR")
                self.assertEqual(result["cycles_completed"], 0)
                self.assertFalse(result["real_trading"])

        mock_monitor.assert_not_called()

    @patch("demo_monitor_loop.monitor_once")
    def test_invalid_intervals(self, mock_monitor):

        invalid_values = [
            -1,
            True,
            "two",
            float("nan"),
            float("inf"),
            float("-inf"),
            10 ** 1000
        ]

        for value in invalid_values:
            with self.subTest(value=str(value)[:30]):
                result = run_monitor_loop(
                    self.engine,
                    interval_seconds=value
                )

                self.assertEqual(result["status"], "ERROR")
                self.assertEqual(result["cycles_completed"], 0)
                self.assertFalse(result["real_trading"])

        mock_monitor.assert_not_called()

    @patch("demo_monitor_loop.monitor_once")
    def test_monitoring_exception_stops_loop(self, mock_monitor):

        mock_monitor.side_effect = RuntimeError(
            "Unexpected monitoring failure"
        )

        result = run_monitor_loop(self.engine)

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 1)
        self.assertEqual(result["results"][0]["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_invalid_monitoring_response(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = None

        result = run_monitor_loop(self.engine)

        self.assertEqual(result["cycles_completed"], 1)
        self.assertEqual(result["results"][0]["status"], "ERROR")
        mock_sleep.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_unknown_and_invalid_statuses_are_rejected(
        self,
        mock_monitor,
        mock_sleep
    ):

        invalid_statuses = [
            "UNKNOWN",
            "",
            None,
            123,
            [],
            {}
        ]

        for status in invalid_statuses:
            with self.subTest(status=repr(status)):
                mock_monitor.reset_mock()
                mock_sleep.reset_mock()

                mock_monitor.return_value = {
                    "status": status,
                    "real_trading": True
                }

                result = run_monitor_loop(
                    self.engine,
                    max_cycles=5,
                    interval_seconds=0
                )

                self.assertEqual(result["status"], "COMPLETED")
                self.assertEqual(result["cycles_completed"], 1)
                self.assertEqual(
                    result["results"][0]["status"],
                    "ERROR"
                )
                self.assertEqual(
                    result["results"][0]["message"],
                    "Unknown monitoring status"
                )
                mock_monitor.assert_called_once()
                mock_sleep.assert_not_called()
                self.assertFalse(result["real_trading"])
                self.assertFalse(
                    result["results"][0]["real_trading"]
                )

    @patch(
        "demo_monitor_loop.time.sleep",
        side_effect=RuntimeError("Wait interrupted")
    )
    @patch("demo_monitor_loop.monitor_once")
    def test_interrupted_wait_is_handled(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "MONITORING"
        }

        result = run_monitor_loop(
            self.engine,
            max_cycles=3,
            interval_seconds=1
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["cycles_completed"], 1)
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_real_trading_always_false(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "MONITORING",
            "real_trading": True
        }

        result = run_monitor_loop(
            self.engine,
            max_cycles=2,
            interval_seconds=0
        )

        self.assertFalse(result["real_trading"])

        for item in result["results"]:
            self.assertFalse(item["real_trading"])


if __name__ == "__main__":
    unittest.main()
