"""ROS 2 Jazzy link diagnostics node monitoring Hz, jitter, latency, and staleness."""

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import Header

from joule0_bringup.link_metrics import LinkMetricsEvaluator

LEVEL_MAP = {
    'OK': DiagnosticStatus.OK,
    'WARN': DiagnosticStatus.WARN,
    'ERROR': DiagnosticStatus.ERROR,
    'STALE': DiagnosticStatus.STALE,
}


class LinkDiagnosticsNode(Node):
    """Evaluate heartbeat/telemetry topic cadence and publish DiagnosticArray."""

    def __init__(self) -> None:
        super().__init__('link_diagnostics')
        self.declare_parameter('monitored_topic', 'safety/heartbeat')
        self.declare_parameter('expected_hz', 10.0)
        self.declare_parameter('min_ok_hz', 8.0)
        self.declare_parameter('warn_jitter_ms', 35.0)
        self.declare_parameter('warn_latency_ms', 80.0)
        self.declare_parameter('error_latency_ms', 200.0)
        self.declare_parameter('stale_timeout_sec', 0.50)
        self.declare_parameter('window_size', 30)
        self.declare_parameter('publish_rate_hz', 2.0)

        self._topic = str(self.get_parameter('monitored_topic').value)
        self._eval = LinkMetricsEvaluator(
            expected_hz=float(self.get_parameter('expected_hz').value),
            min_ok_hz=float(self.get_parameter('min_ok_hz').value),
            warn_jitter_ms=float(self.get_parameter('warn_jitter_ms').value),
            warn_latency_ms=float(self.get_parameter('warn_latency_ms').value),
            error_latency_ms=float(self.get_parameter('error_latency_ms').value),
            stale_timeout_sec=float(self.get_parameter('stale_timeout_sec').value),
            window_size=int(self.get_parameter('window_size').value),
        )

        # Keep deadline INFINITE so diagnostics matches any publisher regardless of offered QoS.
        sub_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self._sub = self.create_subscription(Header, self._topic, self._on_msg, sub_qos)
        self._pub = self.create_publisher(DiagnosticArray, 'diagnostics', 10)

        rate_hz = max(0.5, float(self.get_parameter('publish_rate_hz').value))
        self._timer = self.create_timer(1.0 / rate_hz, self._on_report)
        self.get_logger().info(f'Monitoring link quality on topic: {self._topic}')

    def _now_sec(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _on_msg(self, msg: Header) -> None:
        rx_sec = self._now_sec()
        hdr_sec = float(msg.stamp.sec) + float(msg.stamp.nanosec) * 1e-9
        self._eval.record(rx_sec, hdr_sec if hdr_sec > 0.0 else None)

    def _on_report(self) -> None:
        now = self.get_clock().now()
        stats = self._eval.evaluate(now.nanoseconds * 1e-9)

        arr = DiagnosticArray()
        arr.header.stamp = now.to_msg()
        st = DiagnosticStatus()
        st.name = f'{self.get_namespace().rstrip("/")}/link_diagnostics:{self._topic}'
        st.hardware_id = 'joule0_network_link'
        st.level = LEVEL_MAP[stats.level]
        st.message = stats.summary
        st.values = [
            KeyValue(key='measured_hz', value=f'{stats.measured_hz:.2f}'),
            KeyValue(key='jitter_ms', value=f'{stats.jitter_ms:.2f}'),
            KeyValue(key='mean_latency_ms', value=f'{stats.mean_latency_ms:.2f}'),
            KeyValue(key='estimated_drop_pct', value=f'{stats.estimated_drop_pct:.1f}'),
            KeyValue(key='age_sec', value=f'{stats.age_sec:.3f}'),
        ]
        arr.status.append(st)
        self._pub.publish(arr)

        if stats.level in ('ERROR', 'STALE'):
            self.get_logger().error(stats.summary, throttle_duration_sec=2.0)
        elif stats.level == 'WARN':
            self.get_logger().warn(stats.summary, throttle_duration_sec=2.0)


def main() -> None:
    rclpy.init()
    node = LinkDiagnosticsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
