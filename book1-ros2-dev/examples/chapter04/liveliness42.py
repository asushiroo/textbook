"""Local ROS 2 lab. Run 'sub' first and 'pub' in another terminal."""
import argparse
from time import monotonic

import rclpy
from rclpy.duration import Duration
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.qos import QoSProfile, LivelinessPolicy
from std_msgs.msg import UInt32


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('role', choices=['pub', 'sub'])
    parser.add_argument('--silent', action='store_true',
                        help='Publisher skips liveliness assertions on ticks 16-30')
    args = parser.parse_args()
    role = args.role
    rclpy.init(args=[])
    node = rclpy.create_node('watch42_' + role)
    qos = QoSProfile(
        depth=1, liveliness=LivelinessPolicy.MANUAL_BY_TOPIC,
        liveliness_lease_duration=Duration(seconds=1))
    topic = '/joule0_lab/seq42'
    start = monotonic()

    def log(text):
        print(f'{monotonic() - start:5.2f} s  {text}', flush=True)

    def changed(event):
        log(f'alive={event.alive_count}  not_alive={event.not_alive_count}')

    try:
        if role == 'sub':
            last_rx = None
            warned = False

            def receive(msg):
                nonlocal last_rx, warned
                last_rx = monotonic()
                warned = False
                log(f'seq={msg.data}')

            def check():
                nonlocal warned
                if last_rx is None or warned:
                    return
                if monotonic() - last_rx >= 0.6:
                    log('data timeout')
                    warned = True

            node.create_timer(0.05, check)
            node.create_subscription(
                UInt32, topic, receive, qos,
                event_callbacks=SubscriptionEventCallbacks(liveliness=changed))
        else:
            pub = node.create_publisher(UInt32, topic, qos)
            seq = 0

            def tick():
                nonlocal seq
                seq += 1
                if 16 <= seq <= 30:
                    if seq == 16:
                        log('silent' if args.silent else 'assert only')
                    if not args.silent:
                        pub.assert_liveliness()
                elif 31 <= seq <= 45:
                    if seq == 31:
                        log('silent')
                else:
                    if seq == 46:
                        log('resume')
                    pub.publish(UInt32(data=seq))

            node.create_timer(0.2, tick)
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
