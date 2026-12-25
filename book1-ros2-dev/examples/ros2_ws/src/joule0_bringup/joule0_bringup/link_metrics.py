"""Pure-Python sliding-window link quality metrics (Hz, jitter, latency, drop rate)."""

from collections import deque
from dataclasses import dataclass
import math
from typing import Deque, Optional


@dataclass(frozen=True)
class LinkStats:
    """Aggregated communication quality report over a sliding window."""

    level: str  # 'OK', 'WARN', 'ERROR', 'STALE'
    measured_hz: float
    jitter_ms: float
    mean_latency_ms: float
    estimated_drop_pct: float
    age_sec: float
    summary: str


class LinkMetricsEvaluator:
    """Track message arrival cadence, jitter, and header-to-rx latency."""

    def __init__(
        self,
        expected_hz: float = 10.0,
        min_ok_hz: float = 8.0,
        warn_jitter_ms: float = 35.0,
        warn_latency_ms: float = 80.0,
        error_latency_ms: float = 200.0,
        stale_timeout_sec: float = 0.50,
        window_size: int = 30,
    ) -> None:
        self._expected_hz = float(expected_hz)
        self._min_ok_hz = float(min_ok_hz)
        self._warn_jitter_ms = float(warn_jitter_ms)
        self._warn_latency_ms = float(warn_latency_ms)
        self._error_latency_ms = float(error_latency_ms)
        self._stale_timeout = float(stale_timeout_sec)

        self._rx_times: Deque[float] = deque(maxlen=max(3, int(window_size)))
        self._latencies_ms: Deque[float] = deque(maxlen=max(3, int(window_size)))
        self._last_rx_sec: Optional[float] = None

    def record(self, rx_sec: float, header_stamp_sec: Optional[float] = None) -> None:
        """Add one received message timestamp pair."""
        rx = float(rx_sec)
        self._rx_times.append(rx)
        self._last_rx_sec = rx
        if header_stamp_sec is not None and header_stamp_sec > 0.0:
            self._latencies_ms.append((rx - float(header_stamp_sec)) * 1000.0)

    def evaluate(self, now_sec: float) -> LinkStats:
        """Compute current link health diagnostics."""
        if self._last_rx_sec is None:
            return LinkStats('STALE', 0.0, 0.0, 0.0, 100.0, float('inf'), 'No messages received.')

        age = max(0.0, float(now_sec) - self._last_rx_sec)
        if age > self._stale_timeout:
            return LinkStats(
                'STALE', 0.0, 0.0, 0.0, 100.0, age,
                f'Link stale for {age:.2f} s (> {self._stale_timeout:.2f} s).',
            )

        if len(self._rx_times) < 2:
            return LinkStats('WARN', 0.0, 0.0, 0.0, 0.0, age, 'Warming up sample window.')

        intervals = [
            self._rx_times[i] - self._rx_times[i - 1]
            for i in range(1, len(self._rx_times))
            if self._rx_times[i] > self._rx_times[i - 1]
        ]
        if not intervals:
            return LinkStats('WARN', 0.0, 0.0, 0.0, 0.0, age, 'Duplicate rx timestamps.')

        mean_dt = sum(intervals) / len(intervals)
        measured_hz = 1.0 / mean_dt if mean_dt > 0.0 else 0.0
        variance = sum((dt - mean_dt) ** 2 for dt in intervals) / len(intervals)
        jitter_ms = math.sqrt(variance) * 1000.0
        mean_lat_ms = (
            sum(self._latencies_ms) / len(self._latencies_ms)
            if self._latencies_ms else 0.0
        )
        drop_pct = max(0.0, (1.0 - measured_hz / self._expected_hz) * 100.0)

        # Detect negative latency caused by unsynchronized cross-host clocks.
        if mean_lat_ms < -5.0:
            return LinkStats(
                'WARN', measured_hz, jitter_ms, mean_lat_ms, drop_pct, age,
                'Negative latency detected: check NTP/Chrony clock sync across hosts.',
            )
        if mean_lat_ms >= self._error_latency_ms:
            return LinkStats(
                'ERROR', measured_hz, jitter_ms, mean_lat_ms, drop_pct, age,
                f'Excessive latency ({mean_lat_ms:.1f} ms >= {self._error_latency_ms:.1f} ms).',
            )
        if measured_hz < self._min_ok_hz or jitter_ms > self._warn_jitter_ms or mean_lat_ms >= self._warn_latency_ms:
            return LinkStats(
                'WARN', measured_hz, jitter_ms, mean_lat_ms, drop_pct, age,
                f'Degraded link: {measured_hz:.1f} Hz, jitter {jitter_ms:.1f} ms, lat {mean_lat_ms:.1f} ms.',
            )
        return LinkStats('OK', measured_hz, jitter_ms, mean_lat_ms, drop_pct, age, 'Link nominal.')
