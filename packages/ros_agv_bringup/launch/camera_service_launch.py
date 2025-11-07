import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Launch configuration variables
    save_directory = LaunchConfiguration('save_directory')
    save_images = LaunchConfiguration('save_images')
    image_format = LaunchConfiguration('image_format')

    # Declare launch arguments
    declare_save_directory = DeclareLaunchArgument(
        'save_directory',
        default_value=os.path.expanduser('~/amr_captured_images'),
        description='Directory to save captured images'
    )

    declare_save_images = DeclareLaunchArgument(
        'save_images',
        default_value='true',
        description='Whether to save images to disk'
    )

    declare_image_format = DeclareLaunchArgument(
        'image_format',
        default_value='jpg',
        description='Image format (jpg, png, etc.)'
    )

    # Camera Capture Service Node
    camera_capture_service = Node(
        package='ros_agv_bringup',
        executable='camera_capture_service.py',
        name='camera_capture_service',
        output='screen',
        parameters=[{
            'save_directory': save_directory,
            'save_images': save_images,
            'image_format': image_format,
        }]
    )

    return LaunchDescription([
        declare_save_directory,
        declare_save_images,
        declare_image_format,
        camera_capture_service,
    ])
