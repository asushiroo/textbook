"""ROS 2 Jazzy configurable mock command source for multi-source arbitration labs."""

from typing import List

from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

DEFAULT_JOINTS = ['turret_joint', 'boom_joint', 'arm_joint', 'bucket_joint']


class MockCmdSourceNode(Node):
    """Publish synthetic joint velocity commands to test priority arbitration."""

    def __init__(self) -> None:
        super().__init__('mock_cmd_source')
        self.declare_parameter('source_name', 'auto')
        self.declare_parameter('output_topic', 'cmd/auto')
        self.declare_parameter('joint_names', DEFAULT_JOINTS)
        self.declare_parameter('velocities', [0.20, 0.0, 0.0, 0.0])
        self.declare_parameter('rate_hz', 20.0)
        self.declare_parameter('enabled', False)

        self._source = str(self.get_parameter('source_name').value)
        topic = str(self.get_parameter('output_topic').value)
        self._joints: List[str] = list(self.get_parameter('joint_names').value)
        self._vels: List[float] = [float(v) for v in self.get_parameter('velocities').value]
        self._enabled = bool(self.get_parameter('enabled').value)

        self._pub = self.create_publisher(JointState, topic, 10)
        self.add_on_set_parameters_callback(self._on_params_changed)
        rate_hz = max(1.0, float(self.get_parameter('rate_hz').value))
        self._timer = self.create_timer(1.0 / rate_hz, self._on_tick)
        self.get_logger().info(
            f'Mock source [{self._source}] -> {topic} (enabled={self._enabled}, vels={self._vels})'
        )

    def _on_params_changed(self, params) -> SetParametersResult:
        for param in params:
            if param.name == 'enabled':
                self._enabled = bool(param.value)
                self.get_logger().info(f'Source [{self._source}] enabled={self._enabled}')
            elif param.name == 'velocities':
                vals = [float(v) for v in param.value]
                if len(vals) != len(self._joints):
                    return SetParametersResult(successful=False, reason='Velocity length mismatch.')
                self._vels = vals
        return SetParametersResult(successful=True)

    def _on_tick(self) -> None:
        if not self._enabled:
            return
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self._source
        msg.name = list(self._joints)
        msg.velocity = list(self._vels)
        self._pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = MockCmdSourceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
