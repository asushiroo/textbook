"""Listen to tf2 tree and project bucket_tip coordinates into target frames."""

from geometry_msgs.msg import PointStamped
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.time import Time
from tf2_geometry_msgs import do_transform_point
from tf2_ros import Buffer, TransformException, TransformListener


class BucketTipMonitor(Node):
    """Query bucket_tip pose in base_link and sandpit_frame at a fixed rate."""

    def __init__(self) -> None:
        super().__init__('bucket_tip_monitor')
        self.declare_parameter('target_frame', 'sandpit_frame')
        self.declare_parameter('source_frame', 'bucket_tip')
        self.declare_parameter('tip_offset_x', 0.0)

        self._buffer = Buffer()
        self._listener = TransformListener(self._buffer, self)
        self._pub = self.create_publisher(PointStamped, 'bucket_tip_point', 10)
        self._timer = self.create_timer(0.2, self._on_timer)

    def _on_timer(self) -> None:
        target = self.get_parameter('target_frame').value
        source = self.get_parameter('source_frame').value
        offset_x = float(self.get_parameter('tip_offset_x').value)

        local_pt = PointStamped()
        local_pt.header.frame_id = source
        local_pt.header.stamp = self.get_clock().now().to_msg()
        local_pt.point.x = offset_x
        local_pt.point.y = 0.0
        local_pt.point.z = 0.0

        try:
            tf_stamped = self._buffer.lookup_transform(
                target, source, Time(), timeout=Duration(seconds=0.05)
            )
            world_pt = do_transform_point(local_pt, tf_stamped)
            world_pt.header.stamp = tf_stamped.header.stamp
            self._pub.publish(world_pt)
            self.get_logger().info(
                f'{source} -> {target}: '
                f'x={world_pt.point.x:.4f}, y={world_pt.point.y:.4f}, '
                f'z={world_pt.point.z:.4f} m',
                throttle_duration_sec=1.0,
            )
        except TransformException as exc:
            self.get_logger().warn(
                f'TF lookup failed ({source} -> {target}): {exc}',
                throttle_duration_sec=2.0,
            )


def main() -> None:
    rclpy.init()
    node = BucketTipMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
