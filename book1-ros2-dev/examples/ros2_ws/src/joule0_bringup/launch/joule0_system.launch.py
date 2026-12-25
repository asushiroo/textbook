"""Orchestrated ROS 2 Jazzy bringup for Joule 0: layered YAML, namespace, diagnostics, and safety."""

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    LogInfo,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    LaunchConfiguration,
    PathJoinSubstitution,
    TextSubstitution,
)
from launch_ros.actions import Node, PushRosNamespace
from launch_ros.substitutions import FindPackageShare


def generate_launch_description() -> LaunchDescription:
    bringup_share = FindPackageShare('joule0_bringup')
    desc_share = FindPackageShare('joule0_description')

    robot_ns = LaunchConfiguration('robot_ns')
    profile = LaunchConfiguration('profile')
    use_description = LaunchConfiguration('use_description')
    use_rviz = LaunchConfiguration('use_rviz')
    enable_mock_sources = LaunchConfiguration('enable_mock_sources')
    hw_cmd_topic = LaunchConfiguration('hw_cmd_topic')
    log_level = LaunchConfiguration('log_level')
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Layered YAML hierarchy: Layer 1 (base) -> Layer 2 (safety) -> Layer 3 (scene profile)
    base_yaml = PathJoinSubstitution([bringup_share, 'config', 'common_base.yaml'])
    safety_yaml = PathJoinSubstitution([bringup_share, 'config', 'safety_limits.yaml'])
    profile_yaml = PathJoinSubstitution([
        bringup_share, 'config', [profile, TextSubstitution(text='.yaml')]
    ])
    shared_params = [base_yaml, safety_yaml, profile_yaml, {'use_sim_time': use_sim_time}]

    description_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([desc_share, 'launch', 'display_joule0.launch.py'])
        ),
        launch_arguments={
            'use_gui': 'false',
            'use_adapter': 'false',
            'use_rviz': use_rviz,
        }.items(),
        condition=IfCondition(use_description),
    )

    safety_stack = GroupAction([
        PushRosNamespace(robot_ns),
        description_launch,
        Node(
            package='joule0_bringup',
            executable='cmd_arbiter',
            name='cmd_arbiter',
            parameters=shared_params,
            arguments=['--ros-args', '--log-level', log_level],
            output='screen',
        ),
        Node(
            package='joule0_bringup',
            executable='safety_gate',
            name='safety_gate',
            parameters=shared_params,
            remappings=[('cmd/safe_joint_vel', hw_cmd_topic)],
            arguments=['--ros-args', '--log-level', log_level],
            output='screen',
        ),
        Node(
            package='joule0_bringup',
            executable='link_diagnostics',
            name='link_diagnostics',
            parameters=shared_params,
            arguments=['--ros-args', '--log-level', log_level],
            output='screen',
        ),
        Node(
            package='joule0_bringup',
            executable='heartbeat_pub',
            name='heartbeat_pub',
            parameters=shared_params,
            arguments=['--ros-args', '--log-level', log_level],
            output='screen',
        ),
        # Optional competing mock command sources for Ch.6 arbitration & safety labs
        Node(
            package='joule0_bringup',
            executable='mock_cmd_source',
            name='mock_auto_cmd',
            condition=IfCondition(enable_mock_sources),
            parameters=[{
                'use_sim_time': use_sim_time,
                'source_name': 'auto',
                'output_topic': 'cmd/auto',
                'velocities': [0.20, 0.10, 0.0, 0.0],
                'enabled': False,
            }],
            output='screen',
        ),
        Node(
            package='joule0_bringup',
            executable='mock_cmd_source',
            name='mock_teleop_cmd',
            condition=IfCondition(enable_mock_sources),
            parameters=[{
                'use_sim_time': use_sim_time,
                'source_name': 'teleop',
                'output_topic': 'cmd/teleop',
                'velocities': [-0.50, 0.0, 0.25, 0.0],
                'enabled': False,
            }],
            output='screen',
        ),
    ])

    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_ns', default_value='joule0',
            description='Top-level ROS 2 namespace isolating topics, services, and nodes.',
        ),
        DeclareLaunchArgument(
            'profile', default_value='lab_bench',
            description='Layer-3 parameter profile under config/ (lab_bench or real_machine).',
        ),
        DeclareLaunchArgument(
            'use_description', default_value='false',
            description='Include Chapter 5 joule0_description model and static TF nodes.',
        ),
        DeclareLaunchArgument(
            'use_rviz', default_value='false',
            description='Launch RViz2 when use_description is true.',
        ),
        DeclareLaunchArgument(
            'enable_mock_sources', default_value='true',
            description='Launch mock_auto_cmd and mock_teleop_cmd for arbitration testing.',
        ),
        DeclareLaunchArgument(
            'hw_cmd_topic', default_value='cmd/safe_joint_vel',
            description='Remapped downstream actuator velocity command topic.',
        ),
        DeclareLaunchArgument(
            'log_level', default_value='info',
            description='ROS 2 log severity threshold (debug, info, warn, error, fatal).',
        ),
        DeclareLaunchArgument(
            'use_sim_time', default_value='false',
            description='Use /clock simulation time (prepared for Ch.7 rosbag2/MuJoCo).',
        ),
        SetEnvironmentVariable(
            name='RCUTILS_CONSOLE_OUTPUT_FORMAT',
            value='[{severity}] [{time}] [{name}]: {message}',
        ),
        LogInfo(msg=[
            'Launching Joule 0 safety stack: ns=/', robot_ns,
            ', profile=', profile, ', hw_cmd_topic=', hw_cmd_topic,
        ]),
        safety_stack,
    ])
