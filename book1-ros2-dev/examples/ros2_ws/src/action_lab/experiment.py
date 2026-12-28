#!/usr/bin/python3
"""Run in an isolated turtlesim world starting at theta=0."""
import sys
from time import monotonic

import rclpy
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from turtlesim.action import RotateAbsolute
from turtlesim.msg import Pose


def wait(node, future, stage):
    rclpy.spin_until_future_complete(node, future, timeout_sec=3.0)
    if not future.done():
        raise SystemExit(f'{stage} timeout: check pose before retrying')
    return future.result()


def run(node, mode):
    client = ActionClient(node, RotateAbsolute, '/turtle1/rotate_absolute')
    if not client.wait_for_server(timeout_sec=6.0):
        raise SystemExit('action server unavailable')
    remaining = None
    last = None

    def feedback(msg):
        nonlocal remaining, last
        remaining = msg.feedback.remaining
        if last is None or abs(last - remaining) >= 0.5:
            print(f'remaining={remaining:.3f}')
            last = remaining

    goal = RotateAbsolute.Goal(theta=3.0)
    future = client.send_goal_async(goal, feedback_callback=feedback)
    handle = wait(node, future, 'goal')
    if not handle.accepted:
        raise SystemExit('goal rejected')
    print('accepted')
    result = handle.get_result_async()
    deadline = monotonic() + (0.5 if mode == 'timeout' else 8.0)
    while not result.done():
        rclpy.spin_once(node, timeout_sec=0.05)
        if result.done():
            break
        reached = remaining is not None and abs(remaining) <= 2.0
        expired = monotonic() >= deadline
        if expired or (mode == 'cancel' and reached):
            print('deadline' if expired else f'threshold={remaining:.3f}')
            reply = wait(node, handle.cancel_goal_async(), 'cancel')
            matched = any(g.goal_id == handle.goal_id for g in reply.goals_canceling)
            print(f'cancel accepted={matched}')
            break

    outcome = wait(node, result, 'result')
    names = {GoalStatus.STATUS_SUCCEEDED: 'SUCCEEDED',
             GoalStatus.STATUS_CANCELED: 'CANCELED',
             GoalStatus.STATUS_ABORTED: 'ABORTED'}
    print(f'status={names.get(outcome.status, outcome.status)}')
    print(f'delta={outcome.result.delta:.3f}')
    poses = []
    node.create_subscription(Pose, '/turtle1/pose', poses.append, 1)
    end = monotonic() + 3.0
    while len(poses) < 5 and monotonic() < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    if len(poses) < 5:
        raise SystemExit('pose timeout')
    print(f'theta={poses[-1].theta:.3f} max_abs_w={max(abs(p.angular_velocity) for p in poses):.3f}')


if __name__ == '__main__':
    if sys.argv[1:] not in (['finish'], ['cancel'], ['timeout']):
        raise SystemExit('choose finish, cancel or timeout')
    rclpy.init()
    node = rclpy.create_node('rotation_observer')
    try:
        run(node, sys.argv[1])
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
