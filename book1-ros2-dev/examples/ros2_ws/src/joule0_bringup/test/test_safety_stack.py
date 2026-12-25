"""Unit tests for pure-Python arbitration, safety gate FSM, and link metrics cores."""

import math
import unittest

from joule0_bringup.arbitration_core import CommandArbiterCore, SourceSpec
from joule0_bringup.link_metrics import LinkMetricsEvaluator
from joule0_bringup.safety_core import SafetyGateCore, SafetyState


class TestCommandArbiterCore(unittest.TestCase):
    def setUp(self) -> None:
        self.arbiter = CommandArbiterCore(
            sources=[
                SourceSpec('override', priority=100, timeout_sec=0.30),
                SourceSpec('teleop', priority=60, timeout_sec=0.40),
                SourceSpec('auto', priority=20, timeout_sec=0.50),
            ],
            num_joints=4,
            release_hold_sec=0.25,
        )

    def test_priority_preemption_and_release_holdoff(self) -> None:
        # 1) Auto runs alone -> selected
        self.arbiter.update('auto', [0.2, 0.1, 0.0, 0.0], now_sec=1.00)
        d1 = self.arbiter.select(now_sec=1.05)
        self.assertEqual(d1.active_source, 'auto')
        self.assertEqual(d1.velocities, (0.2, 0.1, 0.0, 0.0))

        # 2) Teleop preempts auto immediately
        self.arbiter.update('teleop', [-0.4, 0.0, 0.2, 0.0], now_sec=1.10)
        d2 = self.arbiter.select(now_sec=1.12)
        self.assertEqual(d2.active_source, 'teleop')
        self.assertEqual(d2.velocities, (-0.4, 0.0, 0.2, 0.0))

        # 3) Teleop stops; after 0.40s timeout (t=1.55), hold-off blocks auto for 0.25s
        self.arbiter.update('auto', [0.2, 0.1, 0.0, 0.0], now_sec=1.50)
        d3 = self.arbiter.select(now_sec=1.55)
        self.assertEqual(d3.active_source, 'holdoff')
        self.assertTrue(d3.in_holdoff)
        self.assertEqual(d3.velocities, (0.0, 0.0, 0.0, 0.0))

        # 4) After hold-off expires (t=1.85 >= 1.55 + 0.25), auto resumes cleanly
        self.arbiter.update('auto', [0.2, 0.1, 0.0, 0.0], now_sec=1.80)
        d4 = self.arbiter.select(now_sec=1.85)
        self.assertEqual(d4.active_source, 'auto')
        self.assertFalse(d4.in_holdoff)

    def test_override_breaks_holdoff_immediately(self) -> None:
        self.arbiter.update('teleop', [0.3, 0.0, 0.0, 0.0], now_sec=1.00)
        self.arbiter.select(now_sec=1.05)
        # Teleop expires at t=1.50 -> enters holdoff until 1.75
        self.arbiter.update('auto', [0.1, 0.0, 0.0, 0.0], now_sec=1.45)
        d_hold = self.arbiter.select(now_sec=1.50)
        self.assertEqual(d_hold.active_source, 'holdoff')

        # Higher-priority override preempts even during holdoff
        self.arbiter.update('override', [0.0, -0.2, 0.0, 0.0], now_sec=1.55)
        d_ovr = self.arbiter.select(now_sec=1.56)
        self.assertEqual(d_ovr.active_source, 'override')
        self.assertEqual(d_ovr.velocities, (0.0, -0.2, 0.0, 0.0))


class TestSafetyGateCore(unittest.TestCase):
    def setUp(self) -> None:
        self.gate = SafetyGateCore(
            max_joint_vel=[0.35, 0.30, 0.35, 0.40],
            heartbeat_timeout_sec=0.50,
            cmd_timeout_sec=0.40,
            require_explicit_reset=True,
            reset_requires_zero_cmd=True,
        )

    def test_boot_latch_arm_clamp_disconnect_and_reset(self) -> None:
        # Boot without heartbeat -> COMMS_LOST, zero velocity
        out0 = self.gate.evaluate(now_sec=0.10)
        self.assertEqual(out0.state, SafetyState.COMMS_LOST)
        self.assertEqual(out0.velocities, (0.0, 0.0, 0.0, 0.0))

        # Heartbeat arrives -> LATCHED_STOP (never auto-arms!)
        self.gate.on_heartbeat(now_sec=0.20)
        out1 = self.gate.evaluate(now_sec=0.25)
        self.assertEqual(out1.state, SafetyState.LATCHED_STOP)
        self.assertEqual(out1.velocities, (0.0, 0.0, 0.0, 0.0))

        # Reject reset if upstream non-zero command is active
        self.gate.on_command([0.20, 0.0, 0.0, 0.0], now_sec=0.30)
        ok_bad, _ = self.gate.request_reset(now_sec=0.35)
        self.assertFalse(ok_bad)

        # Zero command + healthy heartbeat -> reset succeeds -> NORMAL
        self.gate.on_command([0.0, 0.0, 0.0, 0.0], now_sec=0.40)
        ok_good, _ = self.gate.request_reset(now_sec=0.42)
        self.assertTrue(ok_good)
        self.assertEqual(self.gate.state, SafetyState.NORMAL)

        # Over-speed command gets clamped to [0.35, 0.30, 0.35, 0.40]
        self.gate.on_heartbeat(now_sec=0.50)
        self.gate.on_command([-0.90, 0.50, 0.10, -0.20], now_sec=0.52)
        out_clamp = self.gate.evaluate(now_sec=0.55)
        self.assertEqual(out_clamp.state, SafetyState.NORMAL)
        self.assertTrue(out_clamp.clamped)
        self.assertEqual(out_clamp.velocities, (-0.35, 0.30, 0.10, -0.20))

        # Heartbeat disappears -> t=1.05 (> 0.50 + 0.50) -> COMMS_LOST & zeroed!
        out_lost = self.gate.evaluate(now_sec=1.05)
        self.assertEqual(out_lost.state, SafetyState.COMMS_LOST)
        self.assertEqual(out_lost.velocities, (0.0, 0.0, 0.0, 0.0))

        # Heartbeat returns -> stays LATCHED_STOP (no surprise restart!)
        self.gate.on_heartbeat(now_sec=1.20)
        out_latch = self.gate.evaluate(now_sec=1.25)
        self.assertEqual(out_latch.state, SafetyState.LATCHED_STOP)
        self.assertEqual(out_latch.velocities, (0.0, 0.0, 0.0, 0.0))

    def test_estop_and_nan_rejection(self) -> None:
        self.gate.on_heartbeat(now_sec=1.00)
        self.gate.evaluate(now_sec=1.05)
        ok, _ = self.gate.request_reset(now_sec=1.06)
        self.assertTrue(ok)

        # NaN command forces LATCHED_STOP and zero output
        self.gate.on_command([math.nan, 0.0, 0.0, 0.0], now_sec=1.10)
        out_nan = self.gate.evaluate(now_sec=1.12)
        self.assertEqual(out_nan.state, SafetyState.LATCHED_STOP)
        self.assertEqual(out_nan.velocities, (0.0, 0.0, 0.0, 0.0))

        # E-Stop asserted -> ESTOP_ACTIVE, reset denied until released
        self.gate.on_estop(True, now_sec=1.15)
        out_es = self.gate.evaluate(now_sec=1.16)
        self.assertEqual(out_es.state, SafetyState.ESTOP_ACTIVE)
        ok_es, _ = self.gate.request_reset(now_sec=1.17)
        self.assertFalse(ok_es)

        # E-Stop released -> transitions to LATCHED_STOP, then explicit reset works
        self.gate.on_estop(False, now_sec=1.20)
        self.gate.on_heartbeat(now_sec=1.22)
        out_rel = self.gate.evaluate(now_sec=1.25)
        self.assertEqual(out_rel.state, SafetyState.LATCHED_STOP)
        ok_rel, _ = self.gate.request_reset(now_sec=1.26)
        self.assertTrue(ok_rel)


class TestLinkMetricsEvaluator(unittest.TestCase):
    def test_nominal_degraded_and_stale(self) -> None:
        ev = LinkMetricsEvaluator(expected_hz=10.0, min_ok_hz=8.0, stale_timeout_sec=0.50)
        for i in range(10):
            t = 10.0 + i * 0.10
            ev.record(rx_sec=t + 0.015, header_stamp_sec=t)
        s_ok = ev.evaluate(now_sec=10.95)
        self.assertEqual(s_ok.level, 'OK')
        self.assertAlmostEqual(s_ok.measured_hz, 10.0, delta=0.2)
        self.assertAlmostEqual(s_ok.mean_latency_ms, 15.0, delta=0.5)

        s_stale = ev.evaluate(now_sec=12.0)
        self.assertEqual(s_stale.level, 'STALE')

    def test_unsynchronized_clock_warning(self) -> None:
        ev = LinkMetricsEvaluator(expected_hz=10.0)
        for i in range(5):
            t = 20.0 + i * 0.10
            # Sender clock 50 ms ahead of receiver clock -> negative latency
            ev.record(rx_sec=t, header_stamp_sec=t + 0.050)
        stats = ev.evaluate(now_sec=20.45)
        self.assertEqual(stats.level, 'WARN')
        self.assertIn('Negative latency', stats.summary)


if __name__ == '__main__':
    unittest.main()
