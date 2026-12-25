"""Broadcast static transforms connecting sandpit_frame to Joule 0 base_footprint."""

from geometry_msgs.msg import TransformStamped
import rclpy
from rclpy.node import Node
from tf2_ros import StaticTransformBroadcaster

from joule0_description.tf_math import euler_to_quaternion


class SandpitStaticTFNode(Node):
    """Publish static sandpit-to-base_footprint and sandpit-to-dump_zone transforms."""

    def __init__(self) -> None:
        super().__init__('sandpit_static_tf')
        self.declare_parameter('base_x', 0.30)
        self.declare_parameter('base_y', 0.20)
        self.declare_parameter('base_z', 0.00)
        self.declare_parameter('base_yaw', 0.00)

        self._broadcaster = StaticTransformBroadcaster(self)
        self._publish_static_frames()

    def _make_tf(
        self, parent: str, child: str,
        x: float, y: float, z: float,
        roll: float, pitch: float, yaw: float,
    ) -> TransformStamped:
        msg = TransformStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = parent
        msg.child_frame_id = child
        msg.transform.translation.x = float(x)
        msg.transform.translation.y = float(y)
        msg.transform.translation.z = float(z)
        qx, qy, qz, qw = euler_to_quaternion(roll, pitch, yaw)
        msg.transform.rotation.x = qx
        msg.transform.rotation.y = qy
        msg.transform.rotation.z = qz
        msg.transform.rotation.w = qw
        return msg

    def _publish_static_frames(self) -> None:
        bx = self.get_parameter('base_x').value
        by = self.get_parameter('base_y').value
        bz = self.get_parameter('base_z').value
        byaw = self.get_parameter('base_yaw').value

        transforms = [
            self._make_tf('sandpit_frame', 'base_footprint', bx, by, bz, 0.0, 0.0, byaw),
            self._make_tf('sandpit_frame', 'dump_zone', 0.30, 0.65, 0.08, 0.0, 0.0, 0.0),
        ]
        self._broadcaster.sendTransform(transforms)
        self.get_logger().info(
            f'Broadcasted {len(transforms)} static transforms under sandpit_frame.'
        )


def main() -> None:
    rclpy.init()
    node = SandpitStaticTFNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
