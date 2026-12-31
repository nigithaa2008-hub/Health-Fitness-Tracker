"""Run with: python -m unittest -v"""
import unittest
from datetime import date, timedelta

from fitness import Tracker


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.tracker = Tracker(":memory:")
        self.addCleanup(self.tracker.conn.close)

    def test_water_is_added_up(self):
        self.tracker.add("water", 500)
        self.tracker.add("water", 250)
        self.assertEqual(self.tracker.daily("water", 1)[0][1], 750)

    def test_weight_is_averaged(self):
        self.tracker.add("weight", 60)
        self.tracker.add("weight", 62)
        self.assertEqual(self.tracker.daily("weight", 1)[0][1], 61)

    def test_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tracker.add("sleep", 30)

    def test_future_date_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tracker.add("steps", 100, day=date.today() + timedelta(days=1))

    def test_old_entries_are_left_out(self):
        self.tracker.add("steps", 100, day=date.today() - timedelta(days=7))
        self.assertEqual(self.tracker.daily("steps"), [])

    def test_delete(self):
        self.tracker.add("workout", 30, "run")
        entry_id = self.tracker.recent()[0][0]
        self.assertTrue(self.tracker.delete(entry_id))
        self.assertFalse(self.tracker.delete(entry_id))


if __name__ == "__main__":
    unittest.main()
