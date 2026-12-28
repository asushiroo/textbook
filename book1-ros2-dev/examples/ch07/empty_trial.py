import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from rosbags.rosbag2 import Writer
from rosbags.typesys import Stores, get_typestore

store = get_typestore(Stores.ROS2_JAZZY)
with TemporaryDirectory() as tmp:
    path = Path(tmp) / 'empty_trial'
    with Writer(path, version=8) as bag:
        bag.add_connection('/joint_states',
                           'sensor_msgs/msg/JointState', typestore=store)

    db = next(path.glob('*.db3'))
    conn = sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)
    try:
        print(conn.execute('SELECT name, type FROM topics').fetchone())
        print('messages =', conn.execute(
            'SELECT COUNT(*) FROM messages').fetchone()[0])
    finally:
        conn.close()
