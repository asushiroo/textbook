"""ROS 2 Jazzy safety gate node: heartbeat watchdog, latched E-Stop, and velocity clamp."""

from typing import Dict, List

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
import rclpy
from rclpy.duration import Duration
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState
from std_msgs.msg import Bool, Header, String
from std_srvs.srv import Trigger

from joule0_bringup.safety_core import SafetyGateCore, SafetyState

DEFAULT_JOINTS = ['turret_joint', 'boom_joint', 'arm_joint', 'bucket_joint']


class SafetyGateNode(Node):
    """Fail-safe communication gate sitting upstream of Joule 0 actuator commands."""

    def __init__(self) -> None:
        super().__init__('safety_gate')
        self.declare_parameter('joint_names', DEFAULT_JOINTS)
        self.declare_parameter('input_cmd_topic', 'cmd/arbitrated')
        self.declare_parameter('output_cmd_topic', 'cmd/safe_joint_vel')
        self.declare_parameter('heartbeat_topic', 'safety/heartbeat')
        self.declare_parameter('estop_topic', 'safety/estop')
        self.declare_parameter('status_topic', 'safety/status')
        self.declare_parameter('heartbeat_timeout_sec', 0.50)
        self.declare_parameter('cmd_timeout_sec', 0.40)
        self.declare_parameter('output_rate_hz', 20.0)
        self.declare_parameter('max_joint_vel_rad_s', [0.60, 0.45, 0.50, 0.60])
        self.declare_parameter('require_explicit_reset', True)
        self.declare_parameter('reset_requires_zero_cmd', True)
        self.declare_parameter('zero_cmd_epsilon', 0.01)

        self._joints: List[str] = list(self.get_parameter('joint_names').value)
        max_vels = [float(v) for v in self.get_parameter('max_joint_vel_rad_s').value]
        hb_timeout = float(self.get_parameter('heartbeat_timeout_sec').value)
        cmd_timeout = float(self.get_parameter('cmd_timeout_sec').value)

        self._core = SafetyGateCore(
            max_joint_vel=max_vels,
            heartbeat_timeout_sec=hb_timeout,
            cmd_timeout_sec=cmd_timeout,
            require_explicit_reset=bool(self.get_parameter('require_explicit_reset').value),
            reset_requires_zero_cmd=bool(self.get_parameter('reset_requires_zero_cmd').value),
            zero_cmd_epsilon=float(self.get_parameter('zero_cmd_epsilon').value),
        )

        # Latched RELIABLE + TRANSIENT_LOCAL QoS for E-Stop and status topics.
        latched_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        # Heartbeat QoS: BEST_EFFORT with DDS Deadline monitoring (offered <= requested).
        hb_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            deadline=Duration(seconds=hb_timeout),
        )
        hb_callbacks = SubscriptionEventCallbacks(deadline=self._on_hb_deadline_missed)

        self._cmd_sub = self.create_subscription(
            JointState,
            str(self.get_parameter('input_cmd_topic').value),
            self._on_cmd,
            10,
        )
        self._hb_sub = self.create_subscription(
            Header,
            str(self.get_parameter('heartbeat_topic').value),
            self._on_heartbeat,
            hb_qos,
            event_callbacks=hb_callbacks,
        )
        self._estop_sub = self.create_subscription(
            Bool,
            str(self.get_parameter('estop_topic').value),
            self._on_estop,
            latched_qos,
        )

        self._cmd_pub = self.create_publisher(
            JointState, str(self.get_parameter('output_cmd_topic').value), 10
        )
        self._status_pub = self.create_publisher(
            String, str(self.get_parameter('status_topic').value), latched_qos
        )
        self._diag_pub = self.create_publisher(DiagnosticArray, 'diagnostics', 10)
        self._reset_srv = self.create_service(
            Trigger, 'safety/reset_estop', self._on_reset_request
        )

        self._last_state: SafetyState = self._core.state
        self._last_sender = 'none'
        self._deadline_miss_count = 0

        rate_hz = max(1.0, float(self.get_parameter('output_rate_hz').value))
        self._ctrl_timer = self.create_timer(1.0 / rate_hz, self._on_control_tick)
        self._diag_timer = self.create_timer(0.5, self._publish_diagnostics)
        self._publish_status(self._core.state, 'boot_safe_stop')
        self.get_logger().info(
            f'Safety gate active: hb_timeout={hb_timeout:.2f} s, '
            f'max_vel={max_vels} rad/s. Call safety/reset_estop to arm.'
        )

    def _now_sec(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _on_heartbeat(self, msg: Header) -> None:
        self._last_sender = msg.frame_id or 'unknown'
        self._core.on_heartbeat(self._now_sec())

    def _on_hb_deadline_missed(self, event) -> None:
        self._deadline_miss_count += 1
        self.get_logger().error(
            f'DDS heartbeat deadline missed (total={self._deadline_miss_count}); '
            'zero-velocity stop enforced.',
            throttle_duration_sec=1.0,
        )

    def _on_estop(self, msg: Bool) -> None:
        self._core.on_estop(bool(msg.data), self._now_sec())
        if msg.data:
            self.get_logger().fatal('SOFTWARE E-STOP ASSERTED: zeroing actuator commands!')
        else:
            self.get_logger().warn(
                'E-Stop released; gate remains in LATCHED_STOP until safety/reset_estop.'
            )

    def _on_cmd(self, msg: JointState) -> None:
        vel_map: Dict[str, float] = {}
        for idx, jname in enumerate(msg.name):
            if idx < len(msg.velocity):
                vel_map[jname] = float(msg.velocity[idx])
        ordered = [vel_map.get(j, 0.0) for j in self._joints]
        self._core.on_command(ordered, self._now_sec())

    def _on_reset_request(
        self, _request: Trigger.Request, response: Trigger.Response
    ) -> Trigger.Response:
        ok, message = self._core.request_reset(self._now_sec())
        response.success = ok
        response.message = message
        if ok:
            self.get_logger().info(message)
        else:
            self.get_logger().warn(f'Reset rejected: {message}')
        return response

    def _publish_status(self, state: SafetyState, reason: str) -> None:
        msg = String()
        msg.data = f'{state.value}:{reason}'
        self._status_pub.publish(msg)

    def _on_control_tick(self) -> None:
        now = self.get_clock().now()
        out_eval = self._core.evaluate(now.nanoseconds * 1e-9)

        cmd = JointState()
        cmd.header.stamp = now.to_msg()
        cmd.header.frame_id = out_eval.state.value
        cmd.name = list(self._joints)
        cmd.velocity = list(out_eval.velocities)
        self._cmd_pub.publish(cmd)

        if out_eval.state != self._last_state:
            self.get_logger().warn(
                f'Safety state transition: {self._last_state.value} -> '
                f'{out_eval.state.value} ({out_eval.reason})'
            )
            self._last_state = out_eval.state
            self._publish_status(out_eval.state, out_eval.reason)

    def _publish_diagnostics(self) -> None:
        arr = DiagnosticArray()
        arr.header.stamp = self.get_clock().now().to_msg()

        st = DiagnosticStatus()
        st.name = f'{self.get_namespace().rstrip("/")}/safety_gate'
        st.hardware_id = 'joule0_comms_safety'
        if self._core.state == SafetyState.NORMAL:
            st.level = DiagnosticStatus.OK
        elif self._core.state == SafetyState.LATCHED_STOP:
            st.level = DiagnosticStatus.WARN
        else:
            st.level = DiagnosticStatus.ERROR
        st.message = f'state={self._core.state.value}, reason={self._core.fault_reason}'
        st.values = [
            KeyValue(key='state', value=self._core.state.value),
            KeyValue(key='last_heartbeat_sender', value=self._last_sender),
            KeyValue(key='deadline_misses', value=str(self._deadline_miss_count)),
        ]
        arr.status.append(st)
        self._diag_pub.publish(arr)


def main() -> None:
    rclpy.init()
    node = SafetyGateNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
