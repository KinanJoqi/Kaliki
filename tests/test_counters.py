import unittest

from monitor.counters import cpu_times, interfaces, interval


def point(ns, cpu, rx, tx, name="lo"):
    line = f"{name}: {rx} 1 0 0 0 0 0 0 {tx} 1 0 0 0 0 0 0"
    return dict(monotonic_ns=ns, cpu=cpu_times(cpu), interfaces=interfaces(line))


class CounterTests(unittest.TestCase):
    def test_guest_time_not_double_counted(self):
        ticks = cpu_times("cpu  5 1 2 12 0 0 0 0 5 1")
        self.assertEqual(ticks["total"], 20)

    def test_rates_and_cpu(self):
        a = point(0, "cpu 4 0 1 5", 100, 50)
        b = point(2_000_000_000, "cpu 7 0 1 8", 160, 90)
        result = interval(a,b)
        self.assertEqual(result["cpu"]["busy_pct"], 50)
        self.assertEqual(result["interfaces"][0]["rx_bytes_per_s"], 30)

    def test_resets_and_device_changes(self):
        a = point(0, "cpu 5 0 1 5", 100, 50)
        b = point(100, "cpu 2 0 1 20", 5, 90)
        self.assertEqual(interval(a,b)["cpu"]["status"], "reset")
        self.assertEqual(interval(a,b)["interfaces"][0]["status"], "reset")
        b["interfaces"]["eth0"] = b["interfaces"].pop("lo")
        self.assertEqual([x["status"] for x in interval(a,b)["interfaces"]], ["appeared","disappeared"])

    def test_unavailable_and_zero_duration(self):
        a = dict(monotonic_ns=0,cpu=None,interfaces=None)
        with self.assertRaises(ValueError):
            interval(a,a)
        self.assertFalse(interval(a,{**a,"monotonic_ns":1})["network_available"])
