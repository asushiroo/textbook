"""Publish one simulated display value. No machine commands or device limits."""
from math import isfinite, radians
from time import monotonic

import rclpy
from rclpy.duration import Duration
from std_msgs.msg import Float64


def limit_step(current, target, step):
    if not all(map(isfinite, (current, target, step))) or step <= 0:
        raise ValueError('expected finite angles and a positive step')
    delta = max(-step, min(step, target - current))
    return current + delta


def main():
    sample = limit_step(12.5, 13.0, 0.3)
    rclpy.init(args=[])
    node = rclpy.create_node('target41')
    try:
        pub = node.create_publisher(Float64, '/joule0_lab/target41', 1)
        end = monotonic() + 5.0
        while pub.get_subscription_count() == 0:
            if monotonic() >= end:
                print('no subscriber')
                return
            rclpy.spin_once(node, timeout_sec=0.05)
        pub.publish(Float64(data=radians(sample)))
        print(f'sent {sample:.1f} deg')
        if not pub.wait_for_all_acked(Duration(seconds=2)):
            print('ack timeout')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
