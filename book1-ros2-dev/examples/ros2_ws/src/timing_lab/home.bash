#!/usr/bin/env bash
set -eu
case "${1:-}" in
  finish|timeout|cancel) ;;
  *) echo 'choose finish, timeout or cancel' >&2; exit 2 ;;
esac
timeout 8s ros2 service call /reset std_srvs/srv/Empty '{}'
exec ros2 run action_lab experiment "$1"
