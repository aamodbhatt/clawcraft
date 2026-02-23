from collections import defaultdict
from datetime import date
from threading import Lock


class MetricsStore:
    def __init__(self) -> None:
        self._counters: dict[str, int] = defaultdict(int)
        self._lock = Lock()

    def inc(self, key: str, amount: int = 1) -> None:
        with self._lock:
            self._counters[key] += amount

    def inc_daily(self, key: str, amount: int = 1, day: date | None = None) -> None:
        target_day = day or date.today()
        with self._lock:
            self._counters[f"{key}:{target_day.isoformat()}"] += amount

    def daily_value(self, key: str, day: date | None = None) -> int:
        target_day = day or date.today()
        with self._lock:
            return self._counters.get(f"{key}:{target_day.isoformat()}", 0)

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return dict(self._counters)

    def summary(self) -> dict[str, int]:
        return {
            "task_runs_total": self.snapshot().get("task_runs_total", 0),
            "runs_day": self.daily_value("runs"),
            "failures_day": self.daily_value("failures"),
        }


metrics_store = MetricsStore()
