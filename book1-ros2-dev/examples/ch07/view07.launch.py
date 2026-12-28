"""Read-only model viewer. Run in a separate, offline ROS graph, without a driver."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('joule0_description')
    model = PathJoinSubstitution([pkg, 'urdf', 'joule0.urdf.xacro'])
    rviz = PathJoinSubstitution([pkg, 'config', 'joule0_display.rviz'])
    desc = ParameterValue(Command([FindExecutable(name='xacro'), ' ', model]), value_type=str)
    state = LaunchConfiguration('state')
    time = {'use_sim_time': ParameterValue(LaunchConfiguration('sim_time'), value_type=bool)}
    return LaunchDescription([
        DeclareLaunchArgument('state', default_value='/review/joint_states'),
        DeclareLaunchArgument('sim_time', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('gui', default_value='true', choices=['true', 'false']),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[time, {'robot_description': desc}],
             remappings=[('joint_states', state)]),
        Node(package='joule0_description', executable='sandpit_static_tf', parameters=[time]),
        Node(package='joule0_description', executable='bucket_tip_monitor', parameters=[time],
             output='screen'),
        Node(package='rviz2', executable='rviz2', parameters=[time], arguments=['-d', rviz],
             condition=IfCondition(LaunchConfiguration('gui'))),
    ])
