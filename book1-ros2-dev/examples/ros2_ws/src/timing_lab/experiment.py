#!/usr/bin/python3
"""Run after resetting an isolated Jazzy turtlesim. One process, two nodes."""
from collections import deque
from statistics import mean, median
from time import monotonic, monotonic_ns
import argparse

import rclpy
from geometry_msgs.msg import PointStamped, Twist
from rclpy.executors import SingleThreadedExecutor
from rclpy.time import Time
from turtlesim.msg import Pose

N = 61
PERIOD = 0.05


def measure(source, sink, executor, lag):
    samples = {'direct': [], 'held': []}
    publishers = {}
    queue = deque()
    gaps = []
    latest = None

    def pose(msg):
        nonlocal latest
        latest = (monotonic(), msg)

    def receive(msg, channel):
        arrival = monotonic_ns()
        now = sink.get_clock().now()
        stamp = Time.from_msg(msg.header.stamp)
        delay_ms = (now - stamp).nanoseconds / 1e6
        samples[channel].append((arrival, stamp.nanoseconds, delay_ms))

    source.create_subscription(Pose, '/turtle1/pose', pose, 1)
    cmd = source.create_publisher(Twist, '/turtle1/cmd_vel', 1)
    for key in samples:
        topic = '/timing/' + key
        publishers[key] = source.create_publisher(PointStamped, topic, 10)
        sink.create_subscription(PointStamped, topic,
                                 lambda msg, k=key: receive(msg, k), 10)

    def wait_until(test, seconds, error):
        end = monotonic() + seconds
        while not test():
            if monotonic() >= end:
                raise SystemExit(error)
            executor.spin_once(timeout_sec=0.05)

    wait_until(lambda: latest and cmd.get_subscription_count() and
               all(p.get_subscription_count() for p in publishers.values()),
               5, 'missing pose or endpoint: check turtlesim and domain')
    p = latest[1]
    if not (abs(p.x-5.544) < 0.1 and abs(p.y-5.544) < 0.1 and
            abs(p.theta) < 0.01 and p.linear_velocity == p.angular_velocity == 0):
        raise SystemExit('reset turtlesim first')
    drive = Twist()
    requested, limit = 1.6, 1.0
    drive.linear.x = max(-limit, min(requested, limit))
    tick = 0

    def step():
        nonlocal tick
        if monotonic() - latest[0] > 0.2:
            raise SystemExit('stale pose: run discarded')
        if tick < N:
            msg = PointStamped()
            msg.header.frame_id = 'world'
            msg.point.x, msg.point.y = latest[1].x, latest[1].y
            msg.header.stamp = source.get_clock().now().to_msg()
            publishers['direct'].publish(msg)
            queue.append(msg)
            cmd.publish(drive if tick < N - 1 else Twist())
        if tick >= lag:
            old = queue.popleft()
            publishers['held'].publish(old)
            if tick < N:
                gaps.append(msg.point.x - old.point.x)
        tick += 1
        if tick == N + lag:
            timer.cancel()

    print(f'lag={lag} requested={requested} limited={drive.linear.x}', flush=True)
    timer = source.create_timer(PERIOD, step)
    try:
        wait_until(lambda: all(len(rows) >= N for rows in samples.values()),
                   7, 'incomplete sample: discard this run')
    finally:
        timer.cancel()
        cmd.publish(Twist())
    stopped = monotonic()
    wait_until(lambda: latest[0] > stopped and latest[1].linear_velocity == 0,
               2, 'stop not confirmed')
    if [r[1] for r in samples['direct']] != [r[1] for r in samples['held']]:
        raise SystemExit('stamp mismatch: discard this run')
    for key, rows in samples.items():
        arrival, stamps, delays = zip(*rows)
        elapsed = (arrival[-1] - arrival[0]) / 1e9
        if len(rows) != N or min(delays) < 0 or sorted(set(stamps)) != list(stamps):
            raise SystemExit('check clock and publishers')
        print(f'{key} n={len(rows)} span={elapsed:.4f}s '
              f'rate={(len(rows)-1)/elapsed:.2f}Hz mean={mean(delays):.3f}ms')
    print(f'median_dx={median(gaps):.3f} stopped={latest[1].linear_velocity:.1f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('lag', type=int, choices=(0, 1, 2, 3))
    args = parser.parse_args()
    rclpy.init()
    source = rclpy.create_node('position_sampler')
    sink = rclpy.create_node('position_reader')
    executor = SingleThreadedExecutor()
    executor.add_node(source)
    executor.add_node(sink)
    try:
        measure(source, sink, executor, args.lag)
    finally:
        executor.shutdown()
        source.destroy_node()
        sink.destroy_node()
        rclpy.try_shutdown()
