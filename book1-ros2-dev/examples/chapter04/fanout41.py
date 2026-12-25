"""Two local subscribers in one terminal. Only the display leaves."""
from time import monotonic

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState

TOPIC = '/joule0_lab/state41'


def main():
    rclpy.init(args=[])
    node = rclpy.create_node('fanout41')
    counts = {'display': 0, 'recorder': 0}

    def subscribe(role):
        def receive(msg):
            counts[role] += 1
        return node.create_subscription(
            JointState, TOPIC, receive, qos_profile_sensor_data)

    def wait_for(condition):
        end = monotonic() + 10
        while not condition():
            if monotonic() >= end:
                raise TimeoutError('Check the publisher in A and ROS_DOMAIN_ID')
            rclpy.spin_once(node, timeout_sec=0.1)

    def report():
        print(f"subscriptions={node.count_subscribers(TOPIC)} "
              f"display={counts['display']} recorder={counts['recorder']}",
              flush=True)

    try:
        display = subscribe('display')
        subscribe('recorder')
        wait_for(lambda: min(counts.values()) >= 3)
        report()
        node.destroy_subscription(display)
        print('display stopped', flush=True)
        before = counts['recorder']
        wait_for(lambda: counts['recorder'] >= before + 3)
        report()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except TimeoutError as error:
        raise SystemExit(str(error))
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
