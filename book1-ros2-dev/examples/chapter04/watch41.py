"""Observe one local JointState publisher in one simulated session."""
from math import degrees, isfinite

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState


def read_boom(msg):
    names, positions = msg.name, msg.position
    if len(names) != len(positions) or len(set(names)) != len(names):
        return None
    if 'boom_joint' not in names:
        return None
    angle = positions[names.index('boom_joint')]
    return degrees(angle) if isfinite(angle) else None


def main():
    rclpy.init(args=[])
    node = rclpy.create_node('watch41')
    last = None

    def observe(msg):
        nonlocal last
        angle = read_boom(msg)
        stamp = msg.header.stamp
        ns = stamp.sec * 1_000_000_000 + stamp.nanosec
        if angle is None or ns <= 0:
            print('invalid', flush=True)
            return
        if last is None:
            state = 'first'
        elif ns > last:
            state = 'new'
        elif ns == last:
            state = 'repeat'
        else:
            print('time reversed: check source and restart', flush=True)
            return
        last = ns
        print(f'{state} t={ns} boom={angle:.1f} deg', flush=True)

    node.create_subscription(JointState, '/joule0_lab/state41',
                             observe, qos_profile_sensor_data)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
