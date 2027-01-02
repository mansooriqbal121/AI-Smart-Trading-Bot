import unittest
from unittest.mock import Mock, patch

from demo_monitor_loop import run_monitor_loop


class TestDemoMonitorLoopLimits(unittest.TestCase):

    def setUp(self):
        self.engine = Mock()

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_maximum_allowed_cycles(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "MONITORING"
        }

        result = run_monitor_loop(
            self.engine,
            max_cycles=100,
            interval_seconds=0
        )

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 100)
        self.assertEqual(mock_monitor.call_count, 100)
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.monitor_once")
    def test_cycles_above_limit_are_rejected(
        self,
        mock_monitor
    ):
        result = run_monitor_loop(
            self.engine,
            max_cycles=101,
            interval_seconds=0
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["cycles_completed"], 0)
        mock_monitor.assert_not_called()
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.time.sleep")
    @patch("demo_monitor_loop.monitor_once")
    def test_maximum_allowed_interval(
        self,
        mock_monitor,
        mock_sleep
    ):
        mock_monitor.return_value = {
            "status": "MONITORING"
        }

        result = run_monitor_loop(
            self.engine,
            max_cycles=2,
            interval_seconds=60
        )

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 2)
        mock_sleep.assert_called_once_with(60)
        self.assertFalse(result["real_trading"])

    @patch("demo_monitor_loop.monitor_once")
    def test_interval_above_limit_is_rejected(
        self,
        mock_monitor
    ):
        result = run_monitor_loop(
            self.engine,
            max_cycles=2,
            interval_seconds=60.1
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["cycles_completed"], 0)
        mock_monitor.assert_not_called()
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
