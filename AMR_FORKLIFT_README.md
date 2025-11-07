# AMR with Forklift - ROS 2 Humble Implementation

## Overview

This is a complete implementation of an Autonomous Mobile Robot (AMR) with an integrated forklift mechanism in ROS 2 Humble. The robot features:

- **Differential drive base** with two wheels and a caster
- **Forklift mechanism** with vertical (Z-axis) movement via prismatic joint
- **Dual 2D LIDARs** positioned at bottom diagonal corners for enhanced coverage
- **Regular camera** for vision tasks
- **Fisheye camera** for wide-angle perception
- **SLAM capability** using SLAM Toolbox with merged LIDAR data
- **Waypoint navigation** using Nav2 stack

## System Architecture

### Hardware Components

1. **Base Robot**
   - Differential drive with left and right wheels
   - Caster wheel for stability
   - Dimensions: 0.3m x 0.3m x 0.15m chassis

2. **Forklift Mechanism**
   - Prismatic joint for vertical movement
   - Lift range: 0.0m to 0.5m
   - Two parallel forks for load carrying
   - Position-controlled via ros2_control

3. **Sensors**
   - **Left Diagonal LIDAR**: Front-left corner, 45° rotation, 12m range
   - **Right Diagonal LIDAR**: Front-right corner, -45° rotation, 12m range
   - **Regular Camera**: 1280x720, 62° FOV, 30 Hz
   - **Fisheye Camera**: 1280x720, 180° FOV, 20 Hz

### Software Components

- **ros2_control**: Joint control for wheels and forklift
- **SLAM Toolbox**: Mapping using merged LIDAR data
- **Nav2**: Navigation and waypoint following
- **Gazebo**: Simulation environment

## Package Structure

```
packages/
├── ros_agv_description/      # Robot URDF/Xacro definitions
│   └── description/
│       ├── robot.urdf.xacro         # Main robot file
│       ├── robot_core.xacro         # Base robot structure
│       ├── forklift.xacro           # Forklift mechanism
│       ├── dual_lidars.xacro        # Dual LIDAR sensors
│       ├── cameras.xacro            # Camera sensors
│       ├── lidar.xacro              # Original single LIDAR
│       ├── ros2_control.xacro       # Control configuration
│       └── gazebo_control.xacro     # Gazebo plugins
│
├── ros_agv_base/              # Base functionality
│   ├── config/
│   │   ├── nav2_params.yaml         # Nav2 configuration
│   │   ├── slam_toolbox.yaml        # SLAM configuration
│   │   ├── laser_merger.yaml        # LIDAR merger config
│   │   └── ...
│   └── controllers/
│       └── ros_agv_control.yaml     # Controller parameters
│
└── ros_agv_bringup/           # Launch files
    ├── launch/
    │   ├── robot_launch.py          # Base robot bringup
    │   ├── gazebo_launch.py         # Gazebo simulation
    │   ├── slam_launch.py           # SLAM system
    │   ├── navigation_launch.py     # Nav2 navigation
    │   └── amr_complete_launch.py   # Complete system
    └── scripts/
        └── waypoint_follower.py     # Waypoint navigation script
```

## Installation

### Prerequisites

```bash
# Install ROS 2 Humble (if not already installed)
# Follow: https://docs.ros.org/en/humble/Installation.html

# Install required packages
sudo apt update
sudo apt install -y \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-ros2-control \
    ros-humble-ros2-controllers \
    ros-humble-gazebo-ros2-control \
    ros-humble-joint-state-publisher \
    ros-humble-robot-state-publisher \
    ros-humble-xacro \
    ros-humble-nav2-bringup \
    ros-humble-slam-toolbox \
    ros-humble-navigation2 \
    ros-humble-ira-laser-tools
```

### Building

```bash
cd /home/user/ROS-AMR
colcon build --symlink-install
source install/setup.bash
```

## Usage

### 1. Launch Complete System in Gazebo

Launch the full AMR system with Gazebo simulation, SLAM, and navigation:

```bash
ros2 launch ros_agv_bringup amr_complete_launch.py
```

Options:
- `use_sim_time:=true` - Use simulation time (default: true)
- `use_slam:=true` - Enable SLAM (default: true)
- `use_navigation:=true` - Enable navigation (default: true)
- `world:=/path/to/world.sdf` - Custom Gazebo world file

### 2. Launch Individual Components

#### Robot in Gazebo Only
```bash
ros2 launch ros_agv_bringup gazebo_launch.py
```

#### SLAM Only (with robot already running)
```bash
ros2 launch ros_agv_bringup slam_launch.py use_sim_time:=true
```

#### Navigation Only (requires map)
```bash
ros2 launch ros_agv_bringup navigation_launch.py \
    use_sim_time:=true \
    map:=/path/to/map.yaml
```

### 3. Control the Robot

#### Teleoperation
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args --remap /cmd_vel:=/diff_drive_controller/cmd_vel_unstamped
```

#### Control Forklift
```bash
# Raise forklift to 0.3m
ros2 topic pub /forklift_controller/commands std_msgs/msg/Float64MultiArray "data: [0.3]"

# Lower forklift to 0.0m
ros2 topic pub /forklift_controller/commands std_msgs/msg/Float64MultiArray "data: [0.0]"
```

### 4. Waypoint Navigation

#### Using Python Script

Edit and run the waypoint follower script:

```bash
# Edit waypoints in the script
nano /home/user/ROS-AMR/packages/ros_agv_bringup/scripts/waypoint_follower.py

# Run the script
ros2 run ros_agv_bringup waypoint_follower.py
```

#### Using Command Line

Send a navigation goal:

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "
pose:
  header:
    frame_id: 'map'
  pose:
    position:
      x: 2.0
      y: 2.0
      z: 0.0
    orientation:
      w: 1.0"
```

### 5. View Camera Feeds

```bash
# Regular camera
ros2 run rqt_image_view rqt_image_view /camera/image_raw

# Fisheye camera
ros2 run rqt_image_view rqt_image_view /fisheye_camera/image_raw
```

### 6. View LIDAR Data

```bash
# Merged LIDAR scan
ros2 topic echo /scan

# Individual LIDARs
ros2 topic echo /scan_left
ros2 topic echo /scan_right

# Visualize in RViz
rviz2
```

### 7. Mapping with SLAM

1. Launch the complete system or just SLAM
2. Teleoperate the robot to explore the environment
3. Save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

### 8. Camera Capture Service

The AMR includes a lifecycle-managed camera capture service for on-demand image capture.

#### Launch Camera Service

```bash
ros2 launch ros_agv_bringup camera_service_launch.py
```

#### Capture Images via Services

```bash
# Capture from regular camera
ros2 service call /capture_camera_image std_srvs/srv/Trigger

# Capture from fisheye camera
ros2 service call /capture_fisheye_image std_srvs/srv/Trigger

# Capture from both cameras
ros2 service call /capture_both_cameras std_srvs/srv/Trigger
```

Images are saved to `~/amr_captured_images/` by default with timestamps.

**For detailed camera service documentation, see [CAMERA_SERVICE_USAGE.md](CAMERA_SERVICE_USAGE.md)**

## ROS 2 Topics

### Published Topics

- `/scan` - Merged LIDAR data (sensor_msgs/LaserScan)
- `/scan_left` - Left LIDAR data (sensor_msgs/LaserScan)
- `/scan_right` - Right LIDAR data (sensor_msgs/LaserScan)
- `/camera/image_raw` - Regular camera image (sensor_msgs/Image)
- `/fisheye_camera/image_raw` - Fisheye camera image (sensor_msgs/Image)
- `/odom` - Odometry (nav_msgs/Odometry)
- `/tf` - Transform tree (tf2_msgs/TFMessage)
- `/joint_states` - Joint states (sensor_msgs/JointState)

### Subscribed Topics

- `/diff_drive_controller/cmd_vel_unstamped` - Velocity commands (geometry_msgs/Twist)
- `/forklift_controller/commands` - Forklift position commands (std_msgs/Float64MultiArray)

## Configuration

### Adjusting Robot Parameters

Edit `/home/user/ROS-AMR/packages/ros_agv_base/controllers/ros_agv_control.yaml`:

```yaml
diff_drive_controller:
  ros__parameters:
    wheel_separation: 0.35  # Distance between wheels
    wheel_radius: 0.05      # Wheel radius
    linear.x.max_velocity: 0.5   # Max linear speed (m/s)
    angular.z.max_velocity: 2.0  # Max angular speed (rad/s)
```

### Adjusting Navigation Parameters

Edit `/home/user/ROS-AMR/packages/ros_agv_base/config/nav2_params.yaml` for fine-tuning navigation behavior.

### Adjusting SLAM Parameters

Edit `/home/user/ROS-AMR/packages/ros_agv_base/config/slam_toolbox.yaml` for SLAM tuning.

## Troubleshooting

### Controllers not loading
```bash
# Check controller manager
ros2 control list_controllers

# Manually spawn controllers
ros2 run controller_manager spawner diff_drive_controller
ros2 run controller_manager spawner joint_state_broadcaster
ros2 run controller_manager spawner forklift_controller
```

### LIDAR not merging
```bash
# Check if both LIDARs are publishing
ros2 topic hz /scan_left
ros2 topic hz /scan_right

# Check laser merger node
ros2 node info /laser_scan_merger
```

### Navigation not working
```bash
# Check if map is loaded
ros2 topic echo /map --once

# Check if localization is working
ros2 topic echo /amcl_pose

# Verify costmaps
rviz2  # Add Local Costmap and Global Costmap displays
```

## Hardware Deployment

To deploy on real hardware:

1. Update the hardware interface in `ros2_control.xacro`
2. Set `sim_mode:=false` and `use_sim_time:=false`
3. Configure serial ports and sensor interfaces
4. Launch with:

```bash
ros2 launch ros_agv_bringup robot_launch.py sim_mode:=false use_sim_time:=false
```

## Features in Detail

### Forklift Control

The forklift uses a position controller with:
- Range: 0.0 to 0.5 meters
- Max velocity: 0.2 m/s
- Max effort: 100 N

### Dual LIDAR System

The two LIDARs are positioned diagonally to:
- Provide better coverage of the robot's surroundings
- Minimize blind spots
- Improve obstacle detection at corners
- Data is merged into a single `/scan` topic for SLAM and navigation

### Camera System

- **Regular Camera**: For object detection, QR code reading, etc.
- **Fisheye Camera**: For wide-area monitoring and safety

## Development

### Adding New Sensors

1. Create a new `.xacro` file in `ros_agv_description/description/`
2. Include it in `robot.urdf.xacro`
3. Add Gazebo plugin configuration
4. Rebuild the workspace

### Modifying Robot Dimensions

Edit `robot_core.xacro` to change:
- Chassis size
- Wheel positions
- Wheel radius
- Weight distribution

## License

See the main repository LICENSE file.

## Contributing

Contributions are welcome! Please submit issues and pull requests to the main repository.

## References

- [ROS 2 Humble Documentation](https://docs.ros.org/en/humble/)
- [Nav2 Documentation](https://navigation.ros.org/)
- [SLAM Toolbox](https://github.com/SteveMacenski/slam_toolbox)
- [ros2_control](https://control.ros.org/)
