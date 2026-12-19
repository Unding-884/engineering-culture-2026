"""Лічильники запитів та p95 затримки в пам'яті процесу."""

import math
from collections import deque
from typing import Any


class RequestMetrics:
    """Зберігає кількість запитів, помилок 5xx, коди відповідей та затримки."""

    def __init__(self, max_samples: int = 10_000) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: dict[str, int] = {}
        self._durations_ms: deque[float] = deque(maxlen=max_samples)

    def record(self, status_code: int, duration_ms: float) -> None:
        self.requests_total += 1
        if status_code >= 500:
            self.errors_total += 1
        key = str(status_code)
        self.status_codes[key] = self.status_codes.get(key, 0) + 1
        self._durations_ms.append(duration_ms)

    def duration_ms_p95(self) -> float:
        if not self._durations_ms:
            return 0.0
        ordered = sorted(self._durations_ms)
        index = max(0, min(math.ceil(0.95 * len(ordered)) - 1, len(ordered) - 1))
        return round(ordered[index], 2)

    def snapshot(self) -> dict[str, Any]:
        return {
            "requests_total": self.requests_total,
            "errors_total": self.errors_total,
            "status_codes": dict(sorted(self.status_codes.items())),
            "duration_ms_p95": self.duration_ms_p95(),
        }

    def reset(self) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes.clear()
        self._durations_ms.clear()


metrics = RequestMetrics()
