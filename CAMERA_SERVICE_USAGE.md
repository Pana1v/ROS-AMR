# Camera Capture Service - Usage Guide

## Overview

The Camera Capture Service provides a lifecycle-managed ROS 2 node that allows you to capture images from both the regular and fisheye cameras via service calls. This is useful for:

- On-demand image capture
- Inspection tasks
- QR code scanning
- Object recognition triggers
- Documentation and logging

## Features

- **Lifecycle Management**: Proper state management using ROS 2 lifecycle nodes
- **Three Services**: Capture from either camera individually or both at once
- **Automatic Saving**: Images saved with timestamps
- **Configurable**: Output directory and format can be configured

## Installation

The camera capture service is included in the `ros_agv_bringup` package. Ensure you have built the workspace:

```bash
cd /home/user/ROS-AMR
colcon build --symlink-install
source install/setup.bash
```

### Additional Dependencies

Install cv_bridge and OpenCV if not already installed:

```bash
sudo apt install -y \
    ros-humble-cv-bridge \
    python3-opencv
```

## Launching the Service

### With Default Settings

```bash
ros2 launch ros_agv_bringup camera_service_launch.py
```

### With Custom Settings

```bash
ros2 launch ros_agv_bringup camera_service_launch.py \
    save_directory:=/path/to/save/images \
    save_images:=true \
    image_format:=png
```

### Launch Parameters

- `save_directory` (default: `~/amr_captured_images`)
  - Directory where images will be saved

- `save_images` (default: `true`)
  - Set to `false` to disable saving to disk

- `image_format` (default: `jpg`)
  - Image format: jpg, png, bmp, etc.

## Using the Services

The node provides three services:

### 1. Capture Regular Camera Image

```bash
ros2 service call /capture_camera_image std_srvs/srv/Trigger
```

**Response Example:**
```
success: True
message: 'Camera image captured and saved to: /home/user/amr_captured_images/camera_20231107_143022_123456.jpg'
```

### 2. Capture Fisheye Camera Image

```bash
ros2 service call /capture_fisheye_image std_srvs/srv/Trigger
```

**Response Example:**
```
success: True
message: 'Fisheye image captured and saved to: /home/user/amr_captured_images/fisheye_20231107_143025_789012.jpg'
```

### 3. Capture Both Cameras

```bash
ros2 service call /capture_both_cameras std_srvs/srv/Trigger
```

**Response Example:**
```
success: True
message: 'Camera: /home/user/amr_captured_images/camera_20231107_143030_345678.jpg | Fisheye: /home/user/amr_captured_images/fisheye_20231107_143030_901234.jpg'
```

## Lifecycle Management

The camera capture service is a lifecycle node. You can control its state:

### Check Current State

```bash
ros2 lifecycle get /camera_capture_service
```

### Transition States

```bash
# Configure the node
ros2 lifecycle set /camera_capture_service configure

# Activate the node (starts capturing)
ros2 lifecycle set /camera_capture_service activate

# Deactivate the node (stops capturing but keeps services)
ros2 lifecycle set /camera_capture_service deactivate

# Cleanup (removes services)
ros2 lifecycle set /camera_capture_service cleanup

# Shutdown
ros2 lifecycle set /camera_capture_service shutdown
```

### State Diagram

```
[Unconfigured] --configure--> [Inactive] --activate--> [Active]
      ^                           |                        |
      |                           |                        |
      +--------cleanup------------+                        |
      |                                                     |
      +------------------deactivate-----------------------+
```

## Python API Example

You can also call the services from Python:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger


class ImageCaptureClient(Node):
    def __init__(self):
        super().__init__('image_capture_client')

        # Create service clients
        self.camera_client = self.create_client(
            Trigger,
            'capture_camera_image'
        )
        self.fisheye_client = self.create_client(
            Trigger,
            'capture_fisheye_image'
        )
        self.both_client = self.create_client(
            Trigger,
            'capture_both_cameras'
        )

    def capture_camera(self):
        """Capture regular camera image"""
        self.camera_client.wait_for_service()
        request = Trigger.Request()
        future = self.camera_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def capture_fisheye(self):
        """Capture fisheye camera image"""
        self.fisheye_client.wait_for_service()
        request = Trigger.Request()
        future = self.fisheye_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def capture_both(self):
        """Capture both cameras"""
        self.both_client.wait_for_service()
        request = Trigger.Request()
        future = self.both_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()


def main():
    rclpy.init()

    client = ImageCaptureClient()

    # Capture from both cameras
    response = client.capture_both()
    print(f"Success: {response.success}")
    print(f"Message: {response.message}")

    client.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Use Cases

### 1. Periodic Image Capture

Create a timer-based capture:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger


class PeriodicCapture(Node):
    def __init__(self):
        super().__init__('periodic_capture')

        self.client = self.create_client(Trigger, 'capture_both_cameras')

        # Capture every 10 seconds
        self.timer = self.create_timer(10.0, self.timer_callback)

    def timer_callback(self):
        if self.client.service_is_ready():
            request = Trigger.Request()
            future = self.client.call_async(request)
            future.add_done_callback(self.response_callback)

    def response_callback(self, future):
        response = future.result()
        self.get_logger().info(f'Captured: {response.message}')


def main():
    rclpy.init()
    node = PeriodicCapture()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### 2. Waypoint-Based Capture

Capture images at specific waypoints:

```python
# In your waypoint follower, after reaching each waypoint:
capture_response = self.capture_client.call(Trigger.Request())
if capture_response.success:
    self.get_logger().info(f'Captured image at waypoint: {waypoint_name}')
```

### 3. Event-Triggered Capture

Capture on specific events (e.g., object detection):

```python
def object_detected_callback(self, msg):
    # When object is detected, capture image
    response = self.capture_camera()
    if response.success:
        self.get_logger().info(f'Captured image of detected object')
```

## Troubleshooting

### Service not available

```bash
# Check if the node is running
ros2 node list | grep camera_capture

# Check service list
ros2 service list | grep capture

# Check node state
ros2 lifecycle get /camera_capture_service
```

### No images being captured

```bash
# Check if cameras are publishing
ros2 topic hz /camera/image_raw
ros2 topic hz /fisheye_camera/image_raw

# Check node logs
ros2 node info /camera_capture_service
```

### Permission errors

```bash
# Ensure save directory has write permissions
chmod 755 ~/amr_captured_images
```

## Integration with Complete System

To include the camera service in your complete AMR launch:

```python
# Add to your launch file
from launch_ros.actions import Node

camera_service = Node(
    package='ros_agv_bringup',
    executable='camera_capture_service.py',
    name='camera_capture_service',
    output='screen',
    parameters=[{
        'save_directory': '/path/to/images',
        'save_images': True,
        'image_format': 'jpg',
    }]
)
```

## Configuration Files

You can also create a YAML configuration file:

```yaml
# camera_service_params.yaml
camera_capture_service:
  ros__parameters:
    save_directory: "/home/user/amr_images"
    save_images: true
    image_format: "png"
```

Launch with:

```bash
ros2 run ros_agv_bringup camera_capture_service.py \
    --ros-args --params-file camera_service_params.yaml
```

## Advanced Features

### Custom Image Processing

Modify the `save_image` function in `camera_capture_service.py` to add:
- Image preprocessing
- Compression settings
- Metadata embedding
- Cloud upload
- Database storage

### Multiple Camera Support

Extend the service to support additional cameras by:
1. Adding new subscribers
2. Creating new service callbacks
3. Updating the capture_all service

## See Also

- [AMR Forklift Main README](AMR_FORKLIFT_README.md)
- [ROS 2 Lifecycle Nodes](https://design.ros2.org/articles/node_lifecycle.html)
- [ROS 2 Services](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Services/Understanding-ROS2-Services.html)
