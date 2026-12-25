#!/usr/bin/python3
"""Section 4.2. Relay real turtlesim poses to isolated QoS experiments."""
import argparse
from time import monotonic

import rclpy
from rclpy.duration import Duration
from rclpy.event_handler import PublisherEventCallbacks, SubscriptionEventCallbacks
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.qos import (
    DurabilityPolicy as D, LivelinessPolicy as L, QoSProfile,
    ReliabilityPolicy as R, qos_profile_sensor_data,
)
from turtlesim.msg import Pose


class Lab:
    def __init__(self):
        self.relay = rclpy.create_node('pose_relay')
        self.reader = rclpy.create_node('pose_reader')
        self.executor = SingleThreadedExecutor()
        self.executor.add_node(self.relay)
        self.executor.add_node(self.reader)
        self.pose = None
        self.updated = 0.0
        self.relay.create_subscription(
            Pose, '/turtle1/pose', self.update, qos_profile_sensor_data)

    def update(self, msg):
        self.pose = msg
        self.updated = monotonic()

    def sample(self):
        if self.pose is None or monotonic() - self.updated > 0.5:
            raise RuntimeError('No recent /turtle1/pose. Check terminal A.')
        return self.pose

    def wait(self, seconds, ready=None):
        end = monotonic() + seconds
        while monotonic() < end:
            if ready and ready():
                return
            self.executor.spin_once(timeout_sec=0.01)
        if ready and not ready():
            raise RuntimeError('Timed out. Check /turtle1/pose, ROS_DOMAIN_ID and QoS.')

    def reliability(self):
        for offered in (R.BEST_EFFORT, R.RELIABLE):
            topic = '/lab42/' + offered.name.lower()
            pub = self.relay.create_publisher(
                Pose, topic, QoSProfile(depth=1, reliability=offered),
                event_callbacks=PublisherEventCallbacks(incompatible_qos=lambda _: None))
            result = {}

            def subscribe(requested, outcomes):
                def received(msg):
                    outcomes[requested] = 'received'

                def incompatible(event):
                    outcomes[requested] = 'incompatible'

                self.reader.create_subscription(
                    Pose, topic, received, QoSProfile(depth=1, reliability=requested),
                    event_callbacks=SubscriptionEventCallbacks(incompatible_qos=incompatible))

            subscribe(R.BEST_EFFORT, result)
            subscribe(R.RELIABLE, result)
            for _ in range(40):
                pub.publish(self.sample())
                self.wait(0.1)
                if len(result) == 2:
                    break
            print(f'{offered.name}: best_effort={result.get(R.BEST_EFFORT, "unknown")} '
                  f'reliable={result.get(R.RELIABLE, "unknown")}', flush=True)
            if len(result) != 2:
                raise RuntimeError('No conclusive match or QoS event.')

    def history(self):
        topic = '/lab42/snapshot'
        cache = QoSProfile(depth=1, reliability=R.RELIABLE, durability=D.TRANSIENT_LOCAL)
        pub = self.relay.create_publisher(Pose, topic, cache)
        pub.publish(self.sample())
        self.wait(0.5)
        old, live = [], []
        self.reader.create_subscription(Pose, topic, old.append, cache)
        self.reader.create_subscription(
            Pose, topic, live.append,
            QoSProfile(depth=1, reliability=R.RELIABLE, durability=D.VOLATILE))
        self.wait(4, lambda: pub.get_subscription_count() == 2 and old)
        self.wait(0.5)
        print(f'before: transient_local={len(old)} volatile={len(live)}', flush=True)
        pub.publish(self.sample())
        self.wait(4, lambda: len(old) >= 2 and live)
        print(f'after:  transient_local={len(old)} volatile={len(live)}', flush=True)

    def lease(self):
        topic = '/lab42/pose'
        qos = QoSProfile(depth=1, liveliness=L.MANUAL_BY_TOPIC,
                         liveliness_lease_duration=Duration(seconds=1))
        pub = self.relay.create_publisher(Pose, topic, qos)
        last_rx = None
        warned = False
        start = monotonic()

        def log(text):
            print(f'{monotonic() - start:4.2f} s  {text}', flush=True)

        def receive(msg):
            nonlocal last_rx, warned
            if last_rx is None or warned:
                log('pose received')
            last_rx = monotonic()
            warned = False

        def changed(event):
            log(f'alive={event.alive_count} not_alive={event.not_alive_count}')

        def check():
            nonlocal warned
            if last_rx is not None and not warned and monotonic() - last_rx >= 0.6:
                log(f'data timeout (last rx={last_rx - start:.2f} s)')
                warned = True

        self.reader.create_subscription(
            Pose, topic, receive, qos,
            event_callbacks=SubscriptionEventCallbacks(liveliness=changed))
        self.reader.create_timer(0.05, check)
        self.wait(4, lambda: pub.get_subscription_count() == 1)
        # 10 ticks of data, 10 assertions, 10 silent ticks, then recovery.
        for i in range(36):
            if i < 10 or i >= 30:
                if i == 30:
                    log('resume')
                pub.publish(self.sample())
            elif i < 20:
                if i == 10:
                    log('assert only')
                pub.assert_liveliness()
                if i == 19:
                    log('last assertion')
            elif i == 20:
                log('silent')
            self.wait(0.2)

    def close(self):
        self.executor.shutdown()
        self.reader.destroy_node()
        self.relay.destroy_node()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['reliability', 'history', 'lease'])
    args = parser.parse_args()
    rclpy.init(args=[])
    lab = Lab()
    try:
        lab.wait(5, lambda: lab.pose is not None)
        print(f'input: x={lab.pose.x:.3f} y={lab.pose.y:.3f}', flush=True)
        getattr(lab, args.mode)()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        lab.close()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
