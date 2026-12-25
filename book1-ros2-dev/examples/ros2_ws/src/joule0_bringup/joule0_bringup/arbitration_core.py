"""Pure-Python multi-source command arbitration core with priority and release hold-off."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class SourceSpec:
    """Configuration for a single command source."""

    name: str
    priority: int
    timeout_sec: float


@dataclass
class SourceSample:
    """Latest command vector received from one source."""

    velocities: Tuple[float, ...]
    rx_time_sec: float


@dataclass
class ArbitrationDecision:
    """Deterministic output produced at each arbitration tick."""

    active_source: str
    velocities: Tuple[float, ...]
    in_holdoff: bool = False
    reason: str = 'idle'


class CommandArbiterCore:
    """Priority command multiplexer with freshness expiry and anti-chatter release hold."""

    def __init__(
        self,
        sources: List[SourceSpec],
        num_joints: int,
        release_hold_sec: float = 0.25,
    ) -> None:
        if num_joints <= 0:
            raise ValueError('num_joints must be positive.')
        if release_hold_sec < 0.0:
            raise ValueError('release_hold_sec must be non-negative.')

        self._num_joints = num_joints
        self._release_hold_sec = float(release_hold_sec)
        self._zero = tuple(0.0 for _ in range(num_joints))

        # Sort descending by priority; name breaks ties deterministically.
        ordered = sorted(sources, key=lambda s: (-s.priority, s.name))
        self._sources: List[SourceSpec] = ordered
        self._spec_map: Dict[str, SourceSpec] = {s.name: s for s in ordered}
        self._samples: Dict[str, SourceSample] = {}

        self._last_owner: Optional[str] = None
        self._last_owner_priority: int = -1
        self._hold_until_sec: float = 0.0

    def update(self, source_name: str, velocities: List[float], now_sec: float) -> None:
        """Record a fresh command vector from a registered source."""
        if source_name not in self._spec_map:
            raise KeyError(f'Unknown command source: {source_name}')
        if len(velocities) != self._num_joints:
            raise ValueError(
                f'Expected {self._num_joints} joint velocities, got {len(velocities)}.'
            )
        self._samples[source_name] = SourceSample(
            velocities=tuple(float(v) for v in velocities),
            rx_time_sec=float(now_sec),
        )

    def _is_fresh(self, spec: SourceSpec, now_sec: float) -> bool:
        sample = self._samples.get(spec.name)
        if sample is None:
            return False
        age = now_sec - sample.rx_time_sec
        return 0.0 <= age <= spec.timeout_sec

    def select(self, now_sec: float) -> ArbitrationDecision:
        """Select active command source at time now_sec."""
        fresh_specs = [s for s in self._sources if self._is_fresh(s, now_sec)]

        # If previous higher-priority owner just timed out, enforce release hold-off.
        if self._last_owner is not None:
            prev_spec = self._spec_map[self._last_owner]
            if not self._is_fresh(prev_spec, now_sec):
                self._hold_until_sec = max(
                    self._hold_until_sec, now_sec + self._release_hold_sec
                )
                self._last_owner = None

        if not fresh_specs:
            return ArbitrationDecision(
                active_source='none',
                velocities=self._zero,
                in_holdoff=(now_sec < self._hold_until_sec),
                reason='no_fresh_source',
            )

        best = fresh_specs[0]

        # During hold-off window, block lower-priority sources from immediately reclaiming.
        if now_sec < self._hold_until_sec and best.priority < self._last_owner_priority:
            return ArbitrationDecision(
                active_source='holdoff',
                velocities=self._zero,
                in_holdoff=True,
                reason=f'holdoff_blocks_{best.name}',
            )

        # Higher or equal priority source takes control immediately (preemption).
        self._last_owner = best.name
        self._last_owner_priority = best.priority
        self._hold_until_sec = 0.0
        sample = self._samples[best.name]
        return ArbitrationDecision(
            active_source=best.name,
            velocities=sample.velocities,
            in_holdoff=False,
            reason='selected',
        )
