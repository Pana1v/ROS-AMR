#!/usr/bin/env python3
"""
Waypoint Follower Node for AMR
This script allows the AMR to follow a series of waypoints using Nav2
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose, FollowWaypoints
from rclpy.action import ActionClient
from action_msgs.msg import GoalStatus
import math


class WaypointFollower(Node):
    def __init__(self):
        super().__init__('waypoint_follower')

        # Action clients
        self.nav_to_pose_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.follow_waypoints_client = ActionClient(self, FollowWaypoints, 'follow_waypoints')

        self.get_logger().info('Waypoint Follower Node initialized')

    def create_pose(self, x, y, z=0.0, yaw=0.0):
        """Create a PoseStamped message"""
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z

        # Convert yaw to quaternion
        pose.pose.orientation.z = math.sin(yaw / 2.0)
        pose.pose.orientation.w = math.cos(yaw / 2.0)

        return pose

    def navigate_to_pose(self, x, y, z=0.0, yaw=0.0):
        """Navigate to a single pose"""
        self.get_logger().info(f'Navigating to: x={x}, y={y}, yaw={yaw}')

        # Wait for action server
        self.nav_to_pose_client.wait_for_server()

        # Create goal
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = self.create_pose(x, y, z, yaw)

        # Send goal
        send_goal_future = self.nav_to_pose_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_goal_future)

        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return False

        self.get_logger().info('Goal accepted, waiting for result...')

        # Wait for result
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result()

        if result.status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Goal reached successfully!')
            return True
        else:
            self.get_logger().error(f'Goal failed with status: {result.status}')
            return False

    def follow_waypoints(self, waypoints):
        """
        Follow a list of waypoints
        waypoints: list of tuples [(x1, y1, yaw1), (x2, y2, yaw2), ...]
        """
        self.get_logger().info(f'Following {len(waypoints)} waypoints')

        # Wait for action server
        self.follow_waypoints_client.wait_for_server()

        # Create goal with multiple poses
        goal_msg = FollowWaypoints.Goal()
        goal_msg.poses = []

        for i, wp in enumerate(waypoints):
            x, y = wp[0], wp[1]
            yaw = wp[2] if len(wp) > 2 else 0.0
            z = wp[3] if len(wp) > 3 else 0.0

            pose = self.create_pose(x, y, z, yaw)
            goal_msg.poses.append(pose)
            self.get_logger().info(f'Waypoint {i+1}: x={x}, y={y}, yaw={yaw}')

        # Send goal
        send_goal_future = self.follow_waypoints_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_goal_future)

        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Waypoints goal rejected')
            return False

        self.get_logger().info('Waypoints goal accepted, following path...')

        # Wait for result
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result()

        if result.status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('All waypoints reached successfully!')
            return True
        else:
            self.get_logger().error(f'Waypoint following failed with status: {result.status}')
            return False


def main(args=None):
    rclpy.init(args=args)

    waypoint_follower = WaypointFollower()

    # Example waypoints - modify these as needed
    # Format: (x, y, yaw_in_radians)
    example_waypoints = [
        (2.0, 0.0, 0.0),
        (2.0, 2.0, 1.57),  # 90 degrees
        (0.0, 2.0, 3.14),  # 180 degrees
        (0.0, 0.0, 0.0)    # back to start
    ]

    # Uncomment to follow example waypoints
    # waypoint_follower.follow_waypoints(example_waypoints)

    # Or navigate to a single pose
    # waypoint_follower.navigate_to_pose(2.0, 2.0, 0.0, 0.0)

    waypoint_follower.get_logger().info('Waypoint follower ready. Call navigate_to_pose() or follow_waypoints()')
    waypoint_follower.get_logger().info('Example: waypoint_follower.navigate_to_pose(1.0, 1.0, 0.0, 0.0)')

    rclpy.spin(waypoint_follower)

    waypoint_follower.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
