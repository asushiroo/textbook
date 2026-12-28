"""ROS 2 Jazzy Python demonstration. Feed local objects only. No publishers."""
from message_filters import SimpleFilter, TimeSynchronizer, ApproximateTimeSynchronizer
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu
from sync_check import classroom


def run(slop=None):
    left, right = SimpleFilter(), SimpleFilter()
    streams = [left, right]
    if slop is None:
        sync = TimeSynchronizer(streams, queue_size=10)
    else:
        sync = ApproximateTimeSynchronizer(streams, queue_size=10, slop=slop)
    pairs = []
    sync.registerCallback(lambda a, b: pairs.append((a, b)))
    imu, odom = classroom()
    events = [(t, left, Imu) for t in imu] + [(t, right, Odometry) for t in odom]
    for stamp, stream, cls in sorted(events, key=lambda event: event[0]):
        msg = cls()
        msg.header.stamp.sec, msg.header.stamp.nanosec = divmod(stamp, 10**9)
        stream.signalMessage(msg)
    return len(pairs)


if __name__ == '__main__':
    print(f'exact={run()} approx_2ms={run(0.002)}')
