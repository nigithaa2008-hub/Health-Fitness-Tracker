"""Health & Fitness Tracker: python fitness.py"""
import sqlite3
from datetime import date, timedelta

# key: (label, unit, minimum, maximum, how to combine entries from one day)
METRICS = {
    "workout": ("Workout", "minutes", 1, 1440, "SUM"),
    "steps": ("Steps", "steps", 1, 200000, "SUM"),
    "water": ("Water", "ml", 1, 10000, "SUM"),
    "sleep": ("Sleep", "hours", 0.25, 24, "SUM"),
    "weight": ("Weight", "kg", 2, 500, "AVG"),
}


class Tracker:
    def __init__(self, path="fitness.db"):
        self.conn = sqlite3.connect(path)
        with self.conn:
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS entries ("
                "id INTEGER PRIMARY KEY, day TEXT NOT NULL, metric TEXT NOT NULL,"
                "value REAL NOT NULL, note TEXT NOT NULL DEFAULT '')"
            )

    def add(self, metric, value, note="", day=None):
        label, unit, low, high, _ = METRICS[metric]
        if not low <= value <= high:
            raise ValueError(f"{label} must be between {low} and {high} {unit}.")
        day = day or date.today()
        if day > date.today():
            raise ValueError("Date cannot be in the future.")
        with self.conn:
            self.conn.execute(
                "INSERT INTO entries (day, metric, value, note) VALUES (?, ?, ?, ?)",
                (day.isoformat(), metric, value, note),
            )

    def daily(self, metric, days=7):
        """Return [(day, value)] for days that have data."""
        combine = METRICS[metric][4]
        start = date.today() - timedelta(days=days - 1)
        return self.conn.execute(
            f"SELECT day, {combine}(value) FROM entries "
            "WHERE metric = ? AND day >= ? GROUP BY day ORDER BY day",
            (metric, start.isoformat()),
        ).fetchall()

    def recent(self, limit=10):
        return self.conn.execute(
            "SELECT id, day, metric, value, note FROM entries "
            "ORDER BY day DESC, id DESC LIMIT ?", (limit,)
        ).fetchall()

    def delete(self, entry_id):
        with self.conn:
            cur = self.conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        return cur.rowcount == 1


def add_entry(tracker):
    metric = input(f"Type ({', '.join(METRICS)}): ").strip().lower()
    if metric not in METRICS:
        print("Unknown type.")
        return
    value = float(input(f"Value in {METRICS[metric][1]}: "))
    day_text = input("Date YYYY-MM-DD (Enter = today): ").strip()
    day = date.fromisoformat(day_text) if day_text else None
    note = input("Note (optional): ").strip()
    tracker.add(metric, value, note, day)
    print("Saved.")


def show_today(tracker):
    print(f"\nToday, {date.today()}")
    for metric, (label, unit, *_) in METRICS.items():
        rows = tracker.daily(metric, days=1)
        value = f"{rows[0][1]:g} {unit}" if rows else "-"
        print(f"  {label:8} {value}")


def show_week(tracker):
    print("\nLast 7 days")
    for metric, (label, unit, *_) in METRICS.items():
        rows = tracker.daily(metric)
        if not rows:
            continue
        print(f"\n{label} ({unit})")
        top = max(value for _, value in rows)
        for day, value in rows:
            print(f"  {day}  {'#' * max(1, round(value / top * 20)):20} {value:g}")
        average = sum(value for _, value in rows) / len(rows)
        print(f"  Average on logged days: {average:.1f}")


def show_recent(tracker):
    for entry_id, day, metric, value, note in tracker.recent():
        print(f"  #{entry_id}  {day}  {metric:8} {value:g} {METRICS[metric][1]}  {note}")


def delete_entry(tracker):
    show_recent(tracker)
    done = tracker.delete(int(input("ID to delete: ")))
    print("Deleted." if done else "No such entry.")


def main():
    tracker = Tracker()
    actions = {
        "1": ("Add entry", add_entry),
        "2": ("Today's summary", show_today),
        "3": ("Weekly report", show_week),
        "4": ("Recent entries", show_recent),
        "5": ("Delete entry", delete_entry),
    }
    try:
        while True:
            print("\n=== Health & Fitness Tracker ===")
            for key, (title, _) in actions.items():
                print(f"{key}. {title}")
            print("0. Exit")
            choice = input("Choose: ").strip()
            if choice == "0":
                break
            if choice not in actions:
                print("Invalid choice.")
                continue
            try:
                actions[choice][1](tracker)
            except ValueError as error:
                print(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        tracker.conn.close()


if __name__ == "__main__":
    main()
