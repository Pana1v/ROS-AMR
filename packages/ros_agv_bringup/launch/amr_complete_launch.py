"""
Complete AMR System Launch File
This launch file brings up the entire AMR system with:
- Forklift mechanism
- Dual diagonal LIDARs
- Regular and fisheye cameras
- SLAM for mapping
- Nav2 for waypoint navigation
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch import conditions
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    # Get package directories
    pkg_ros_agv_bringup = get_package_share_directory('ros_agv_bringup')

    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_slam = LaunchConfiguration('use_slam')
    use_navigation = LaunchConfiguration('use_navigation')
    world = LaunchConfiguration('world')

    # Declare launch arguments
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    declare_use_slam = DeclareLaunchArgument(
        'use_slam',
        default_value='true',
        description='Whether to run SLAM'
    )

    declare_use_navigation = DeclareLaunchArgument(
        'use_navigation',
        default_value='true',
        description='Whether to run Nav2 for navigation'
    )

    declare_world = DeclareLaunchArgument(
        'world',
        default_value='',
        description='Full path to world model file to load'
    )

    # Launch Gazebo simulation
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_agv_bringup, 'launch', 'gazebo_launch.py')
        ),
        launch_arguments={
            'world': world,
            'x_pose': '0.0',
            'y_pose': '0.0',
            'z_pose': '0.1'
        }.items()
    )

    # Launch SLAM
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_agv_bringup, 'launch', 'slam_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time
        }.items(),
        condition=conditions.IfCondition(use_slam)
    )

    # Launch Navigation
    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_agv_bringup, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time
        }.items(),
        condition=conditions.IfCondition(use_navigation)
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_use_slam,
        declare_use_navigation,
        declare_world,
        gazebo_launch,
        slam_launch,
        navigation_launch,
    ])
