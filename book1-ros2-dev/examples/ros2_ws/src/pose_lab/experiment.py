#!/usr/bin/python3
"""Section 4.3: record real poses and feed an unchanged single-turtle reader."""
import argparse
from math import degrees
from time import monotonic

import rclpy
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from turtlesim.msg import Pose
from pose_interfaces.msg import NamedPose, PoseSample

OLD = '/lab43/turtle1/sample'
NEW = '/lab43/named_pose'


def record(node, pose, seq):
    return PoseSample(
        recorded_at=node.get_clock().now().to_msg(),
        seq=seq, x=pose.x, y=pose.y, theta_rad=pose.theta)


def report(tag, msg):
    t = msg.recorded_at
    print(f'{tag} seq={msg.seq} x={msg.x:.3f} y={msg.y:.3f} '
          f'angle={degrees(msg.theta_rad):.1f} deg '
          f't={t.sec}.{t.nanosec:09d}', flush=True)


class Experiment:
    def __init__(self):
        self.loop = SingleThreadedExecutor()
        self.source = self.add_node('pose_recorder')
        self.reader = self.add_node('single_reader')
        self.last_seq = 0
        self.received = []
        self.reader.create_subscription(PoseSample, OLD, self.receive, 10)

    def add_node(self, name):
        node = rclpy.create_node(name)
        self.loop.add_node(node)
        return node

    def wait(self, ready, hint):
        stop = monotonic() + 5.0
        while not ready():
            if monotonic() > stop:
                raise RuntimeError('Timeout: ' + hint)
            self.loop.spin_once(timeout_sec=0.05)

    def capture(self, name, count):
        rows = []
        topic = f'/{name}/pose'

        def on_pose(pose):
            rows.append(record(self.source, pose, len(rows) + 1))

        sub = self.source.create_subscription(Pose, topic, on_pose, qos_profile_sensor_data)
        try:
            self.wait(lambda: len(rows) >= count, 'check ' + topic)
        finally:
            self.source.destroy_subscription(sub)
        return rows

    def receive(self, msg):
        self.received.append(msg)
        if msg.seq <= self.last_seq:
            report('skip', msg)
            return
        self.last_seq = msg.seq
        report('keep', msg)

    def replay(self):
        pub = self.source.create_publisher(PoseSample, OLD, 10)
        self.wait(lambda: pub.get_subscription_count() > 0, OLD)
        first, second = self.capture('turtle1', 2)
        for i, msg in enumerate((first, first, second), 1):
            pub.publish(msg)
            self.wait(lambda: len(self.received) >= i, OLD)
        if self.received != [first, first, second] or self.last_seq != 2:
            raise RuntimeError('Unexpected replay result')

    def bridge(self):
        adapter = self.add_node('turtle1_adapter')
        out = adapter.create_publisher(PoseSample, OLD, 10)
        seen = []

        def adapt(msg):
            seen.append(msg)
            report(msg.turtle_name, msg.sample)
            if msg.turtle_name == 'turtle1':
                out.publish(msg.sample)

        adapter.create_subscription(NamedPose, NEW, adapt, 10)
        pub = self.source.create_publisher(NamedPose, NEW, 10)
        self.wait(lambda: pub.get_subscription_count() and out.get_subscription_count(),
                  'check endpoints')
        # Send turtle2 first: an unfiltered adapter would give the reader the wrong pose.
        two = self.capture('turtle2', 1)[0]
        one = self.capture('turtle1', 1)[0]
        pub.publish(NamedPose(turtle_name='turtle2', sample=two))
        pub.publish(NamedPose(turtle_name='turtle1', sample=one))
        self.wait(lambda: len(seen) >= 2 and self.received, 'check adapter')
        if self.received != [one] or self.last_seq != 1:
            raise RuntimeError('Unexpected record on the old topic')
        print('named=2 forwarded=1', flush=True)

    def close(self):
        for node in self.loop.get_nodes():
            node.destroy_node()
        self.loop.shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['replay', 'bridge'])
    args = parser.parse_args()
    rclpy.init(args=[])
    experiment = Experiment()
    try:
        getattr(experiment, args.mode)()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        experiment.close()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
