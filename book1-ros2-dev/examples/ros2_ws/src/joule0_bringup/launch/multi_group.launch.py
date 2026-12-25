"""Dual-group namespace isolation bringup (e.g., group_a and group_b on one host/LAN)."""

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description() -> LaunchDescription:
    system_launch = PathJoinSubstitution([
        FindPackageShare('joule0_bringup'), 'launch', 'joule0_system.launch.py'
    ])

    group_a = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(system_launch),
        launch_arguments={
            'robot_ns': 'group_a',
            'profile': 'lab_bench',
            'use_description': 'false',
            'enable_mock_sources': 'true',
            'hw_cmd_topic': 'actuator/joint_vel_cmd',
        }.items(),
    )

    group_b = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(system_launch),
        launch_arguments={
            'robot_ns': 'group_b',
            'profile': 'lab_bench',
            'use_description': 'false',
            'enable_mock_sources': 'true',
            'hw_cmd_topic': 'actuator/joint_vel_cmd',
        }.items(),
    )

    return LaunchDescription([group_a, group_b])
