"""Launch Joule 0 robot_state_publisher, optional GUI slider, static TF, and RViz2."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description() -> LaunchDescription:
    pkg_share = FindPackageShare('joule0_description')
    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'joule0.urdf.xacro'])
    rviz_config = PathJoinSubstitution([pkg_share, 'config', 'joule0_display.rviz'])
    adapter_cfg = PathJoinSubstitution([pkg_share, 'config', 'adapter_params.yaml'])

    use_gui = LaunchConfiguration('use_gui')
    use_adapter = LaunchConfiguration('use_adapter')
    use_rviz = LaunchConfiguration('use_rviz')

    robot_description = ParameterValue(
        Command([FindExecutable(name='xacro'), ' ', xacro_file]),
        value_type=str,
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_gui', default_value='true',
            description='Enable joint_state_publisher_gui for offline model validation.',
        ),
        DeclareLaunchArgument(
            'use_adapter', default_value='false',
            description='Enable joule0_state_adapter (mutually exclusive with use_gui).',
        ),
        DeclareLaunchArgument(
            'use_rviz', default_value='true',
            description='Start RViz2 with preconfigured Joule 0 display.',
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen',
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            condition=IfCondition(use_gui),
            output='screen',
        ),
        Node(
            package='joule0_description',
            executable='joule0_state_adapter',
            parameters=[adapter_cfg],
            condition=IfCondition(use_adapter),
            output='screen',
        ),
        Node(
            package='joule0_description',
            executable='sandpit_static_tf',
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            condition=IfCondition(use_rviz),
            output='screen',
        ),
    ])
