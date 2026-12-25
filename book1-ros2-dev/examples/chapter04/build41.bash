#!/usr/bin/env bash
# Build only the unmodified demo_cpp_topic package from the reader's copy.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
here=$(cd "$(dirname "$0")" && pwd)
root=$(realpath "$here/../../..")
if [[ -z "$ROSBOOK_SRC" ]]; then
  if [[ ! -d "$root/ref" && -d "$root/textbook/ref" ]]; then
    root="$root/textbook"
  fi
  candidates=("$root"/ref/01*/ros2bookcode-master)
  ROSBOOK_SRC="${candidates[0]}"
fi
pkg="$ROSBOOK_SRC/chapt3/topic_ws/src/demo_cpp_topic"
if [[ ! -f "$pkg/src/turtle_control.cpp" || ! -f "$pkg/src/turtle_circle.cpp" ]]; then
  echo '请将 ROSBOOK_SRC 设为随书代码 ros2bookcode-master 的绝对路径。' >&2
  exit 1
fi
pkg=$(realpath "$pkg")
ros2 pkg prefix turtlesim >/dev/null
mkdir -p "$here/../ros2_ws/build/ref01"
cd "$here/../ros2_ws"
cp -R "$pkg" build/ref01/
colcon build --paths build/ref01/demo_cpp_topic --packages-select demo_cpp_topic \
  --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3 -DBUILD_TESTING=OFF
