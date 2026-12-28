#!/usr/bin/python3
"""Draw two segments with an unmarked move in between. Start after /reset."""
from time import monotonic

import rclpy
from turtlesim.msg import Pose
from turtlesim.srv import SetPen, TeleportAbsolute


def call(node, client, request):
    if not client.wait_for_service(timeout_sec=3.0):
        raise RuntimeError(f"unavailable: {client.srv_name}")
    future = client.call_async(request)
    rclpy.spin_until_future_complete(node, future, timeout_sec=3.0)
    if not future.done():
        raise RuntimeError(f"response timeout: {client.srv_name}")
    return future.result()


def draw(node):
    pen = node.create_client(SetPen, '/turtle1/set_pen')
    move = node.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
    latest = None

    def receive(msg):
        nonlocal latest
        latest = msg

    node.create_subscription(Pose, '/turtle1/pose', receive, 1)
    for x, y, off in [(2., 2., 1), (8., 2., 0), (8., 8., 1), (2., 8., 0)]:
        call(node, pen, SetPen.Request(r=255, g=255, b=255, width=3, off=off))
        call(node, move, TeleportAbsolute.Request(x=x, y=y, theta=0.0))
        latest = None
        end = monotonic() + 3.0
        while monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.1)
            if latest and abs(latest.x - x) < 0.01 and abs(latest.y - y) < 0.01:
                print(f"off={off}  pose=({latest.x:.3f}, {latest.y:.3f})")
                break
        else:
            raise RuntimeError(f"pose timeout: target=({x}, {y})")


def main():
    rclpy.init()
    node = rclpy.create_node('pen_client')
    try:
        draw(node)
    except RuntimeError as error:
        raise SystemExit(str(error)) from error
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
