"""Write only synthetic, non-command ROS 2 data. No connection to a ROS graph."""
import sys
from pathlib import Path
import numpy as np
from rosbags.rosbag2 import Writer
from rosbags.typesys import Stores, get_typestore

store = get_typestore(Stores.ROS2_JAZZY)
Time = store.types['builtin_interfaces/msg/Time']
Header = store.types['std_msgs/msg/Header']
JointState = store.types['sensor_msgs/msg/JointState']
MS = 1_000_000


def header(ms, frame):
    return Header(Time(*divmod(ms * MS, 10**9)), frame)


def make(folder):
    if folder.exists():
        raise FileExistsError(f'Choose a new directory: {folder}')
    rows = []
    for i in range(81):
        t = 30_000 + 50 * i
        q = min(60, max(20, i)) * 0.005
        names = ['turret_joint', 'boom_joint', 'arm_joint', 'bucket_joint']
        pos = [0.0, q, 0.40, 0.15]
        if i == 40:  # A valid reordering: names and positions must move together.
            names.reverse()
            pos.reverse()
        msg = JointState(header(t, ''), names, np.array(pos), np.array([]), np.array([]))
        rows.append((t + (36 if i == 40 else 4), '/joint_states', msg))
    for t in (31_008, 32_016, 32_024, 32_987):
        rows.append((t + 4, '/lab/frame', header(t, 'camera_color_optical_frame')))
    with Writer(folder, version=8) as bag:
        conns = {topic: bag.add_connection(topic, cls.__msgtype__, typestore=store)
                 for topic, cls in [('/joint_states', JointState), ('/lab/frame', Header)]}
        for ms, topic, msg in sorted(rows, key=lambda row: row[0]):
            bag.write(conns[topic], ms * MS, store.serialize_cdr(msg, msg.__msgtype__))
    print(f'{folder}: 81 joint states + 4 frame headers')


if __name__ == '__main__':
    make(Path(sys.argv[1] if len(sys.argv) > 1 else 'demo07'))
