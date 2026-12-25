"""ROS 2 Jazzy operator heartbeat publisher with live fault-injection parameters."""

import random

from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import Header


class HeartbeatPublisherNode(Node):
    """Publish periodic operator heartbeat; supports drop/delay/disconnect simulation."""

    def __init__(self) -> None:
        super().__init__('heartbeat_pub')
        self.declare_parameter('topic', 'safety/heartbeat')
        self.declare_parameter('sender_id', 'operator_workstation')
        self.declare_parameter('rate_hz', 10.0)
        self.declare_parameter('alive', True)
        self.declare_parameter('drop_rate', 0.0)
        self.declare_parameter('extra_delay_ms', 0.0)

        topic = str(self.get_parameter('topic').value)
        self._sender = str(self.get_parameter('sender_id').value)
        rate_hz = max(1.0, float(self.get_parameter('rate_hz').value))
        self._alive = bool(self.get_parameter('alive').value)
        self._drop_rate = float(self.get_parameter('drop_rate').value)
        self._extra_delay_ms = float(self.get_parameter('extra_delay_ms').value)

        # Offered deadline (0.25 s) <= safety_gate requested deadline (>= 0.35 s).
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            deadline=Duration(seconds=0.25),
        )
        self._pub = self.create_publisher(Header, topic, qos)
        self.add_on_set_parameters_callback(self._on_params_changed)
        self._timer = self.create_timer(1.0 / rate_hz, self._on_tick)
        self.get_logger().info(
            f'Heartbeat publisher active on {topic} at {rate_hz:.1f} Hz (sender={self._sender}).'
        )

    def _on_params_changed(self, params) -> SetParametersResult:
        for param in params:
            if param.name == 'alive':
                self._alive = bool(param.value)
                self.get_logger().warn(f'Fault injection: alive={self._alive}')
            elif param.name == 'drop_rate':
                val = float(param.value)
                if not 0.0 <= val <= 1.0:
                    return SetParametersResult(successful=False, reason='drop_rate must be in [0, 1].')
                self._drop_rate = val
                self.get_logger().warn(f'Fault injection: drop_rate={self._drop_rate:.2f}')
            elif param.name == 'extra_delay_ms':
                self._extra_delay_ms = max(0.0, float(param.value))
                self.get_logger().warn(f'Fault injection: extra_delay_ms={self._extra_delay_ms:.1f}')
        return SetParametersResult(successful=True)

    def _on_tick(self) -> None:
        if not self._alive:
            return
        if self._drop_rate > 0.0 and random.random() < self._drop_rate:
            return

        now_ns = self.get_clock().now().nanoseconds
        stamped_ns = max(0, now_ns - int(self._extra_delay_ms * 1e6))
        msg = Header()
        msg.stamp.sec = int(stamped_ns // 1_000_000_000)
        msg.stamp.nanosec = int(stamped_ns % 1_000_000_000)
        msg.frame_id = self._sender
        self._pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = HeartbeatPublisherNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
