import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # Get package directories
    pkg_ros_agv_description = get_package_share_directory('ros_agv_description')
    pkg_ros_agv_base = get_package_share_directory('ros_agv_base')

    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')
    sim_mode = LaunchConfiguration('sim_mode')

    # Declare launch arguments
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    declare_sim_mode = DeclareLaunchArgument(
        'sim_mode',
        default_value='false',
        description='Whether running in simulation mode'
    )

    # Robot description
    robot_description_path = os.path.join(
        pkg_ros_agv_description,
        'description',
        'robot.urdf.xacro'
    )

    robot_description = ParameterValue(
        Command(['xacro ', robot_description_path, ' sim_mode:=', sim_mode]),
        value_type=str
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': robot_description
        }]
    )

    # Joint State Publisher (for manual control in non-simulation)
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # Controller configuration file path
    controller_config = os.path.join(
        pkg_ros_agv_base,
        'controllers',
        'ros_agv_control.yaml'
    )

    # Controller Manager
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[
            {'robot_description': robot_description},
            controller_config
        ],
        output='screen',
    )

    # Spawn controllers
    diff_drive_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller'],
        output='screen',
    )

    joint_broad_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen',
    )

    forklift_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['forklift_controller'],
        output='screen',
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_sim_mode,
        robot_state_publisher,
        joint_state_publisher,
        controller_manager,
        joint_broad_spawner,
        diff_drive_spawner,
        forklift_spawner,
    ])
