"""Adapt raw Joule 0 joint feedback into standard ROS 2 /joint_states."""

import math
from typing import Dict

import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState

DEFAULT_JOINTS = ['turret_joint', 'boom_joint', 'arm_joint', 'bucket_joint']


class Joule0StateAdapter(Node):
    """Map device raw joint feedback (unit/sign/offset) to standard JointState (rad)."""

    def __init__(self) -> None:
        super().__init__('joule0_state_adapter')
        self.declare_parameter('raw_state_topic', '/joule0/raw_joint_states')
        self.declare_parameter('output_topic', '/joint_states')
        self.declare_parameter('input_unit', 'deg')
        self.declare_parameter('stale_timeout_sec', 0.5)
        self.declare_parameter('joint_names', DEFAULT_JOINTS)
        self.declare_parameter('axis_signs', [1.0, -1.0, 1.0, 1.0])
        self.declare_parameter('zero_offsets_rad', [0.0, 0.0, 0.0, 0.0])

        raw_topic = self.get_parameter('raw_state_topic').value
        out_topic = self.get_parameter('output_topic').value
        self._unit = str(self.get_parameter('input_unit').value).lower()
        self._timeout = float(self.get_parameter('stale_timeout_sec').value)

        names = list(self.get_parameter('joint_names').value)
        signs = list(self.get_parameter('axis_signs').value)
        offsets = list(self.get_parameter('zero_offsets_rad').value)
        self._mapping: Dict[str, tuple[float, float]] = {
            name: (float(s), float(off))
            for name, s, off in zip(names, signs, offsets)
        }

        sub_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self._sub = self.create_subscription(
            JointState, raw_topic, self._on_raw_state, sub_qos
        )
        self._pub = self.create_publisher(JointState, out_topic, 10)
        self._last_rx = self.get_clock().now()
        self._watchdog = self.create_timer(0.5, self._check_freshness)
        self.get_logger().info(
            f'Adapting {raw_topic} ({self._unit}) -> {out_topic} (rad)'
        )

    def _on_raw_state(self, msg: JointState) -> None:
        if len(msg.name) != len(msg.position):
            self.get_logger().error('Mismatched name/position length in raw JointState.')
            return

        out = JointState()
        now = self.get_clock().now()
        out.header.stamp = now.to_msg()
        scale = math.pi / 180.0 if self._unit == 'deg' else 1.0

        for idx, raw_name in enumerate(msg.name):
            if raw_name not in self._mapping:
                continue
            sign, offset = self._mapping[raw_name]
            angle_rad = sign * (msg.position[idx] * scale) + offset
            out.name.append(raw_name)
            out.position.append(angle_rad)
            if idx < len(msg.velocity):
                out.velocity.append(sign * (msg.velocity[idx] * scale))

        if len(out.name) == len(self._mapping):
            self._pub.publish(out)
            self._last_rx = now
        else:
            self.get_logger().warn(
                f'Incomplete joint set ({len(out.name)}/{len(self._mapping)}); frame skipped.',
                throttle_duration_sec=2.0,
            )

    def _check_freshness(self) -> None:
        age = (self.get_clock().now() - self._last_rx).nanoseconds * 1e-9
        if age > self._timeout:
            self.get_logger().warn(
                f'No fresh raw joint state for {age:.2f} s; RViz2 posture may be stale.',
                throttle_duration_sec=2.0,
            )


def main() -> None:
    rclpy.init()
    node = Joule0StateAdapter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
