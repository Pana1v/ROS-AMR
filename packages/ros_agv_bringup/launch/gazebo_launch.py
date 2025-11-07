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
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    # Launch configuration variables
    world = LaunchConfiguration('world')
    x_pose = LaunchConfiguration('x_pose')
    y_pose = LaunchConfiguration('y_pose')
    z_pose = LaunchConfiguration('z_pose')

    # Declare launch arguments
    declare_world = DeclareLaunchArgument(
        'world',
        default_value='',
        description='Full path to world model file to load'
    )

    declare_x_pose = DeclareLaunchArgument(
        'x_pose',
        default_value='0.0',
        description='X position of robot spawn'
    )

    declare_y_pose = DeclareLaunchArgument(
        'y_pose',
        default_value='0.0',
        description='Y position of robot spawn'
    )

    declare_z_pose = DeclareLaunchArgument(
        'z_pose',
        default_value='0.1',
        description='Z position of robot spawn'
    )

    # Gazebo launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world}.items()
    )

    # Robot description
    robot_description_path = os.path.join(
        pkg_ros_agv_description,
        'description',
        'robot.urdf.xacro'
    )

    robot_description = ParameterValue(
        Command(['xacro ', robot_description_path, ' sim_mode:=true']),
        value_type=str
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'robot_description': robot_description
        }]
    )

    # Spawn robot in Gazebo
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'amr_forklift',
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose
        ],
        output='screen'
    )

    # Controller configuration file path
    controller_config = os.path.join(
        pkg_ros_agv_base,
        'controllers',
        'ros_agv_control.yaml'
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
        declare_world,
        declare_x_pose,
        declare_y_pose,
        declare_z_pose,
        gazebo,
        robot_state_publisher,
        spawn_entity,
        joint_broad_spawner,
        diff_drive_spawner,
        forklift_spawner,
    ])
