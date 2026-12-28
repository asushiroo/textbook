"""Joule 0 boom and stick kinematics for Section 2.5. No hardware or motor interface.

Run with --preview for a deterministic calculation without ROS 2.
The command topic and motion limits belong to this teaching model only.
"""

from dataclasses import dataclass
import math
import sys
import time


@dataclass
class BoomDemo:
    """One boom pulse with a fixed stick angle relative to the boom."""

    max_speed = 0.30  # rad/s
    duration = 0.50   # s
    boom = -0.60      # rad relative to turret, positive clockwise in side view
    stick = 1.60      # rad relative to boom
    names = ("arm_joint", "boom_joint")
    start: float = 0.0
    speed: float = 0.0
    used: bool = False
    end: float = 0.0

    def command(self, value, now):
        if not math.isfinite(value) or abs(value) > self.max_speed:
            self.stop(now)
            return "Rejected: speed outside demo range"
        if value == 0.0:
            self.stop(now)
            return "Zero speed"
        if self.used:
            return "Ignored: restart the demo to allow another pulse"
        self.used = True
        self.start = now
        self.end = now + self.duration
        self.speed = value
        return "Pulse accepted"

    def stop(self, now):
        if self.used:
            self.end = min(now, self.end)

    def state(self, now):
        elapsed = max(0.0, min(now, self.end) - self.start)
        boom_angle = self.boom + self.speed * elapsed
        velocity = self.speed if self.start <= now < self.end else 0.0
        return [self.stick, boom_angle], [0.0, velocity]


def preview():
    model = BoomDemo()
    model.command(0.20, 0.0)
    print("t(s)   q_stick  q_boom  w_stick  w_boom")
    for t in (-0.10, 0.0, 0.25, 0.50, 0.75):
        q, w = model.state(t)
        print(f"{t:5.2f}  {q[0]:7.2f}  {q[1]:6.2f}  {w[0]:7.2f}  {w[1]:6.2f}")


def main():
    import rclpy
    from rclpy.executors import ExternalShutdownException
    from sensor_msgs.msg import JointState
    from std_msgs.msg import Float64

    rclpy.init()
    node = rclpy.create_node("boom_demo")
    model = BoomDemo()
    pub = node.create_publisher(JointState, "/joule0_sim/states", 10)

    def publish():
        msg = JointState()
        msg.header.stamp = node.get_clock().now().to_msg()
        msg.name = list(model.names)
        q, w = model.state(time.monotonic())
        msg.position = q
        msg.velocity = w
        pub.publish(msg)

    def receive(msg):
        result = model.command(msg.data, time.monotonic())
        publish()
        node.get_logger().info(result)

    node.create_subscription(Float64, "/joule0_sim/boom_vel", receive, 1)
    node.create_timer(0.05, publish)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        preview()
    else:
        main()
