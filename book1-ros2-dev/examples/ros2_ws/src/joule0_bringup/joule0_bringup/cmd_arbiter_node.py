"""ROS 2 Jazzy multi-source command arbiter node for Joule 0."""

from typing import Dict, List

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState
from std_msgs.msg import String

from joule0_bringup.arbitration_core import CommandArbiterCore, SourceSpec

DEFAULT_JOINTS = ['turret_joint', 'boom_joint', 'arm_joint', 'bucket_joint']


class CommandArbiterNode(Node):
    """Arbitrate competing command streams by priority, freshness, and release hold-off."""

    def __init__(self) -> None:
        super().__init__('cmd_arbiter')
        self.declare_parameter('joint_names', DEFAULT_JOINTS)
        self.declare_parameter('source_names', ['override', 'teleop', 'auto'])
        self.declare_parameter('source_topics', ['cmd/override', 'cmd/teleop', 'cmd/auto'])
        self.declare_parameter('source_priorities', [100, 60, 20])
        self.declare_parameter('source_timeouts_sec', [0.30, 0.40, 0.50])
        self.declare_parameter('release_hold_sec', 0.25)
        self.declare_parameter('output_topic', 'cmd/arbitrated')
        self.declare_parameter('active_source_topic', 'arbiter/active_source')
        self.declare_parameter('publish_rate_hz', 20.0)

        self._joints: List[str] = list(self.get_parameter('joint_names').value)
        names = list(self.get_parameter('source_names').value)
        topics = list(self.get_parameter('source_topics').value)
        priorities = list(self.get_parameter('source_priorities').value)
        timeouts = list(self.get_parameter('source_timeouts_sec').value)
        hold_sec = float(self.get_parameter('release_hold_sec').value)

        if not (len(names) == len(topics) == len(priorities) == len(timeouts)):
            raise ValueError('source_* parameter lists must have equal length.')

        specs = [
            SourceSpec(name=str(n), priority=int(p), timeout_sec=float(t))
            for n, p, t in zip(names, priorities, timeouts)
        ]
        self._core = CommandArbiterCore(
            sources=specs, num_joints=len(self._joints), release_hold_sec=hold_sec
        )

        self._subs = []
        for name, topic in zip(names, topics):
            sub = self.create_subscription(
                JointState,
                str(topic),
                lambda msg, src=str(name): self._on_cmd(src, msg),
                10,
            )
            self._subs.append(sub)

        out_topic = str(self.get_parameter('output_topic').value)
        owner_topic = str(self.get_parameter('active_source_topic').value)
        owner_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self._cmd_pub = self.create_publisher(JointState, out_topic, 10)
        self._owner_pub = self.create_publisher(String, owner_topic, owner_qos)

        self._last_owner_announced = ''
        rate_hz = max(1.0, float(self.get_parameter('publish_rate_hz').value))
        self._timer = self.create_timer(1.0 / rate_hz, self._on_tick)
        self.get_logger().info(
            f'Command arbiter ready: sources={list(zip(names, priorities))}, '
            f'hold={hold_sec:.2f} s -> {out_topic}'
        )

    def _now_sec(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _on_cmd(self, source_name: str, msg: JointState) -> None:
        vel_map: Dict[str, float] = {}
        for idx, jname in enumerate(msg.name):
            if idx < len(msg.velocity):
                vel_map[jname] = float(msg.velocity[idx])
        ordered = [vel_map.get(j, 0.0) for j in self._joints]
        self._core.update(source_name, ordered, self._now_sec())

    def _on_tick(self) -> None:
        now = self.get_clock().now()
        decision = self._core.select(now.nanoseconds * 1e-9)

        out = JointState()
        out.header.stamp = now.to_msg()
        out.header.frame_id = decision.active_source
        out.name = list(self._joints)
        out.velocity = list(decision.velocities)
        self._cmd_pub.publish(out)

        if decision.active_source != self._last_owner_announced:
            self._last_owner_announced = decision.active_source
            owner_msg = String()
            owner_msg.data = decision.active_source
            self._owner_pub.publish(owner_msg)
            self.get_logger().info(
                f'Active command source switched -> {decision.active_source} '
                f'({decision.reason})'
            )


def main() -> None:
    rclpy.init()
    node = CommandArbiterNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
