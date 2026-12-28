#!/usr/bin/python3
"""Jazzy turtlesim lab. One active goal, one threshold per run."""
from time import monotonic

import rclpy
from action_msgs.msg import GoalStatus
from rcl_interfaces.msg import SetParametersResult
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger
from turtlesim.action import RotateAbsolute
from turtlesim.srv import TeleportAbsolute


class TurnLab(Node):
    def __init__(self):
        super().__init__('turn_lab')
        self.busy = False
        self.add_on_set_parameters_callback(self.validate)
        self.declare_parameter('cancel_at', 2.0)
        self.move = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.turn = ActionClient(self, RotateAbsolute, '/turtle1/rotate_absolute')
        self.create_service(Trigger, '~/start', self.start)

    def validate(self, params):
        for p in params:
            if p.name == 'cancel_at' and not 0.1 <= p.value <= 2.9:
                return SetParametersResult(successful=False,
                                           reason='expected 0.1 to 2.9 rad')
        return SetParametersResult(successful=True)

    def start(self, request, response):
        if self.busy:
            response.message = 'busy'
            return response
        self.limit = self.get_parameter('cancel_at').value
        self.busy = True
        response.success = True
        response.message = f'queued cancel_at={self.limit:.3f}'
        return response

    def wait(self, future):
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        if not future.done():
            raise SystemExit('response timeout: check pose and restart the lab')
        return future.result()

    def feedback(self, msg):
        self.left = abs(msg.feedback.remaining)

    def run_once(self):
        if not self.move.wait_for_service(timeout_sec=4.0):
            self.get_logger().error('position service unavailable')
            return
        if not self.turn.wait_for_server(timeout_sec=6.0):
            self.get_logger().error('rotation server unavailable')
            return
        pose = TeleportAbsolute.Request(x=5.5, y=5.5, theta=0.0)
        self.wait(self.move.call_async(pose))
        self.left = None
        goal = RotateAbsolute.Goal(theta=3.0)
        handle = self.wait(self.turn.send_goal_async(goal, feedback_callback=self.feedback))
        if not handle.accepted:
            self.get_logger().error('goal rejected')
            return
        result = handle.get_result_async()
        end = monotonic() + 8.0
        while not result.done():
            rclpy.spin_once(self, timeout_sec=0.05)
            if result.done():
                break
            reached = self.left is not None and self.left <= self.limit
            if reached or monotonic() >= end:
                cause = f'remaining={self.left:.3f}' if reached else 'deadline'
                reply = self.wait(handle.cancel_goal_async())
                ok = any(g.goal_id == handle.goal_id for g in reply.goals_canceling)
                self.get_logger().info(f'{cause} cancel accepted={ok}')
                break
        status = self.wait(result).status
        state = {GoalStatus.STATUS_CANCELED: 'CANCELED',
                 GoalStatus.STATUS_SUCCEEDED: 'SUCCEEDED',
                 GoalStatus.STATUS_ABORTED: 'ABORTED'}.get(status, str(status))
        self.get_logger().info(f'cancel_at={self.limit:.3f} status={state}')


def main():
    rclpy.init()
    node = TurnLab()
    try:
        while rclpy.ok():
            rclpy.spin_once(node)
            if node.busy:
                node.run_once()
                node.busy = False
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
