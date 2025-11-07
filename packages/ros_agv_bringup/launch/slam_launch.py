import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Get package directories
    pkg_ros_agv_base = get_package_share_directory('ros_agv_base')

    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Declare launch arguments
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    # Laser scan merger config
    laser_merger_config = os.path.join(
        pkg_ros_agv_base,
        'config',
        'laser_merger.yaml'
    )

    # SLAM Toolbox config
    slam_config = os.path.join(
        pkg_ros_agv_base,
        'config',
        'slam_toolbox.yaml'
    )

    # Laser Scan Merger (merges the two diagonal LIDARs)
    laser_scan_merger = Node(
        package='ira_laser_tools',
        executable='laserscan_multi_merger',
        name='laser_scan_merger',
        output='screen',
        parameters=[
            laser_merger_config,
            {'use_sim_time': use_sim_time}
        ]
    )

    # SLAM Toolbox
    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_config,
            {'use_sim_time': use_sim_time}
        ]
    )

    return LaunchDescription([
        declare_use_sim_time,
        laser_scan_merger,
        slam_toolbox,
    ])
