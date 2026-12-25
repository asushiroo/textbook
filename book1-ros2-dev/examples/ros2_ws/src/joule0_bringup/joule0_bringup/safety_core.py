"""Pure-Python fail-safe state machine for heartbeat, E-Stop, and velocity clamping."""

from dataclasses import dataclass
from enum import Enum
import math
from typing import List, Optional, Tuple


class SafetyState(str, Enum):
    """Communication-layer safety gate states (fail-safe latch semantics)."""

    NORMAL = 'NORMAL'
    ESTOP_ACTIVE = 'ESTOP_ACTIVE'
    COMMS_LOST = 'COMMS_LOST'
    LATCHED_STOP = 'LATCHED_STOP'


@dataclass(frozen=True)
class SafetyOutput:
    """Clamped or zeroed actuator command along with safety state summary."""

    state: SafetyState
    velocities: Tuple[float, ...]
    clamped: bool
    reason: str


class SafetyGateCore:
    """Enforce heartbeat watchdog, latched E-Stop, command staleness, and velocity caps."""

    def __init__(
        self,
        max_joint_vel: List[float],
        heartbeat_timeout_sec: float = 0.50,
        cmd_timeout_sec: float = 0.40,
        require_explicit_reset: bool = True,
        reset_requires_zero_cmd: bool = True,
        zero_cmd_epsilon: float = 0.01,
    ) -> None:
        if not max_joint_vel or any(v <= 0.0 for v in max_joint_vel):
            raise ValueError('All max_joint_vel entries must be strictly positive.')
        self._max_vel = tuple(float(v) for v in max_joint_vel)
        self._zero = tuple(0.0 for _ in max_joint_vel)
        self._hb_timeout = float(heartbeat_timeout_sec)
        self._cmd_timeout = float(cmd_timeout_sec)
        self._require_reset = bool(require_explicit_reset)
        self._reset_requires_zero = bool(reset_requires_zero_cmd)
        self._zero_eps = float(zero_cmd_epsilon)

        # Boot into LATCHED_STOP until healthy heartbeat arrives and reset is confirmed
        # (or NORMAL once first heartbeat arrives if explicit boot latch not tripped).
        self._state: SafetyState = SafetyState.COMMS_LOST
        self._estop_asserted: bool = False
        self._last_hb_sec: Optional[float] = None
        self._last_cmd_sec: Optional[float] = None
        self._last_cmd_vel: Tuple[float, ...] = self._zero
        self._fault_reason: str = 'awaiting_initial_heartbeat'

    @property
    def state(self) -> SafetyState:
        return self._state

    @property
    def fault_reason(self) -> str:
        return self._fault_reason

    def on_heartbeat(self, now_sec: float) -> None:
        self._last_hb_sec = float(now_sec)

    def on_estop(self, engaged: bool, now_sec: float) -> None:
        self._estop_asserted = bool(engaged)
        if self._estop_asserted:
            self._state = SafetyState.ESTOP_ACTIVE
            self._fault_reason = f'estop_engaged_at_{now_sec:.3f}'

    def on_command(self, velocities: List[float], now_sec: float) -> None:
        if len(velocities) != len(self._max_vel):
            raise ValueError('Velocity vector length mismatch.')
        # Reject NaN or Inf immediately by forcing a safe zero vector.
        if any(not math.isfinite(v) for v in velocities):
            self._last_cmd_vel = self._zero
            self._last_cmd_sec = float(now_sec)
            if self._state == SafetyState.NORMAL:
                self._state = SafetyState.LATCHED_STOP
            self._fault_reason = 'non_finite_command_rejected'
            return
        self._last_cmd_vel = tuple(float(v) for v in velocities)
        self._last_cmd_sec = float(now_sec)

    def _heartbeat_healthy(self, now_sec: float) -> bool:
        if self._last_hb_sec is None:
            return False
        age = now_sec - self._last_hb_sec
        return 0.0 <= age <= self._hb_timeout

    def _cmd_is_fresh(self, now_sec: float) -> bool:
        if self._last_cmd_sec is None:
            return False
        age = now_sec - self._last_cmd_sec
        return 0.0 <= age <= self._cmd_timeout

    def _cmd_is_effectively_zero(self, now_sec: float) -> bool:
        if not self._cmd_is_fresh(now_sec):
            return True
        return all(abs(v) <= self._zero_eps for v in self._last_cmd_vel)

    def request_reset(self, now_sec: float) -> Tuple[bool, str]:
        """Attempt to clear LATCHED_STOP and return to NORMAL safely."""
        if self._estop_asserted:
            return False, 'Cannot reset: E-Stop is still asserted.'
        if not self._heartbeat_healthy(now_sec):
            return False, 'Cannot reset: heartbeat link is not healthy.'
        if self._reset_requires_zero and not self._cmd_is_effectively_zero(now_sec):
            return (
                False,
                'Cannot reset: upstream command is non-zero; stop motion sources first.',
            )
        self._state = SafetyState.NORMAL
        self._fault_reason = 'ok'
        return True, 'Safety gate reset to NORMAL.'

    def evaluate(self, now_sec: float) -> SafetyOutput:
        """Advance fail-safe FSM and return safe velocity vector."""
        hb_ok = self._heartbeat_healthy(now_sec)

        # Priority 1: E-Stop overrides everything.
        if self._estop_asserted:
            self._state = SafetyState.ESTOP_ACTIVE
            return SafetyOutput(self._state, self._zero, False, 'estop_active')

        # Priority 2: Missing or expired heartbeat triggers COMMS_LOST.
        if not hb_ok:
            self._state = SafetyState.COMMS_LOST
            self._fault_reason = 'heartbeat_timeout'
            return SafetyOutput(self._state, self._zero, False, 'heartbeat_timeout')

        # Priority 3: Fault cleared physically, transition into LATCHED_STOP unless auto-clear.
        if self._state in (SafetyState.ESTOP_ACTIVE, SafetyState.COMMS_LOST):
            if self._require_reset:
                self._state = SafetyState.LATCHED_STOP
                return SafetyOutput(
                    self._state, self._zero, False, 'latched_requires_explicit_reset'
                )
            self._state = SafetyState.NORMAL
            self._fault_reason = 'ok'

        if self._state == SafetyState.LATCHED_STOP:
            return SafetyOutput(
                self._state, self._zero, False, f'latched:{self._fault_reason}'
            )

        # NORMAL state: output zero if command stream is stale, else clamp to limits.
        if not self._cmd_is_fresh(now_sec):
            return SafetyOutput(self._state, self._zero, False, 'cmd_timeout_idle')

        clamped = False
        safe_vels: List[float] = []
        for vel, limit in zip(self._last_cmd_vel, self._max_vel):
            if abs(vel) > limit:
                clamped = True
                safe_vels.append(math.copysign(limit, vel))
            else:
                safe_vels.append(vel)

        reason = 'clamped' if clamped else 'ok'
        return SafetyOutput(self._state, tuple(safe_vels), clamped, reason)
