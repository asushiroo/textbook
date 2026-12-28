# Time when the recorder received Pose, using its ROS clock.
builtin_interfaces/Time recorded_at
# Starts at 1 for each turtle in one recording run.
uint64 seq
# Position in the turtlesim window.
float32 x
float32 y
# Positive counterclockwise from the positive x axis, in radians.
float32 theta_rad
