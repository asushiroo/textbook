"""Read one bag offline. Do not publish. Pairing assumes a shared, verified epoch."""
import argparse
import csv
from bisect import bisect_left
from math import isfinite
from pathlib import Path
from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_typestore

MS = 1_000_000
JOINT = 'sensor_msgs/msg/JointState'
FRAME = 'std_msgs/msg/Header'


def boom(msg):
    names, pos = msg.name, msg.position
    if len(names) != len(pos) or len(set(names)) != len(names):
        raise ValueError('bad name/position arrays')
    if 'boom_joint' not in names:
        raise ValueError('missing boom_joint')
    q = float(pos[names.index('boom_joint')])
    if not isfinite(q):
        raise ValueError('invalid boom angle')
    return q


def read(folder, topic, frame):
    states, frames = [], []
    store = get_typestore(Stores.ROS2_JAZZY)
    with AnyReader([folder], default_typestore=store) as bag:
        selected = [c for c in bag.connections if c.topic in (topic, frame)]
        if not any(c.topic == topic for c in selected):
            raise ValueError('state topic missing')
        for c in selected:
            if c.msgtype != (JOINT if c.topic == topic else FRAME):
                raise ValueError(f'wrong type: {c.topic} {c.msgtype}')
        for c, recorded, data in bag.messages(connections=selected):
            m = bag.deserialize(data, c.msgtype)
            st = m.header.stamp if c.topic == topic else m.stamp
            t = st.sec * 10**9 + st.nanosec
            target = states if c.topic == topic else frames
            if t <= 0 or (target and t <= target[-1][0]):
                raise ValueError(f'{c.topic}: zero, repeated or reversed stamp; inspect run')
            target.append((t, recorded, boom(m) if c.topic == topic else None))
    if not states:
        raise ValueError('no state samples')
    return states, frames


def nearest(stamps, target):
    if not stamps:
        raise ValueError('no stamps')
    i = bisect_left(stamps, target)
    return min(range(max(i - 1, 0), min(i + 1, len(stamps))),
               key=lambda j: (abs(stamps[j] - target), stamps[j]))


def audit(folder, output, topic='/joint_states', frame='/lab/frame', limit=20):
    states, frames = read(folder, topic, frame)
    stamps = [row[0] for row in states]
    with output.open('x', encoding='utf-8', newline='') as f:
        out = csv.writer(f)
        out.writerow(['header_ns', 'bag_ns', 'boom_rad'])
        out.writerows(states)
    print(f'states={len(states)} frames={len(frames)}')
    if len(states) > 1:
        intervals = [(b[1] - a[1]) / MS for a, b in zip(states, states[1:])]
        print(f'bag_gap_ms={min(intervals):.1f}..{max(intervals):.1f}')
    count = 0
    for t, _, _ in frames:
        j = nearest(stamps, t)
        dt = (stamps[j] - t) / MS
        ok = abs(dt) <= limit
        count += int(ok)
        print(f'{t / 1e9:.3f} -> {stamps[j] / 1e9:.3f}  {dt:+.1f} ms  '
              + (f'{states[j][2]:.3f} rad' if ok else 'REJECT'))
    if frames:
        print(f'accepted={count}/{len(frames)} ({100 * count / len(frames):.1f}%)')
    else:
        print('pairing=N/A (no frame headers)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bag', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--topic', default='/joint_states')
    parser.add_argument('--frame', default='/lab/frame')
    parser.add_argument('--limit-ms', type=int, default=20)
    args = parser.parse_args()
    if args.limit_ms < 0 or args.frame == args.topic:
        parser.error('use distinct topics and a nonnegative tolerance')
    audit(args.bag, args.output, args.topic, args.frame, args.limit_ms)
