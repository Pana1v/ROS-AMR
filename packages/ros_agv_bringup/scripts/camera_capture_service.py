#!/usr/bin/env python3
"""
Camera Capture Service Node with Lifecycle Management
Provides services to capture images from regular and fisheye cameras
"""

import rclpy
from rclpy.lifecycle import LifecycleNode, LifecycleState, TransitionCallbackReturn
from rclpy.lifecycle import Publisher
from sensor_msgs.msg import Image
from std_srvs.srv import Trigger
from cv_bridge import CvBridge
import cv2
import os
from datetime import datetime


class CameraCaptureService(LifecycleNode):
    def __init__(self):
        super().__init__('camera_capture_service')

        # CV Bridge for image conversion
        self.bridge = CvBridge()

        # Storage for latest images
        self.latest_camera_image = None
        self.latest_fisheye_image = None

        # Service servers (will be created in on_configure)
        self.capture_camera_srv = None
        self.capture_fisheye_srv = None
        self.capture_both_srv = None

        # Subscribers (will be created in on_activate)
        self.camera_sub = None
        self.fisheye_sub = None

        # Save directory
        self.save_dir = os.path.expanduser('~/amr_captured_images')

        self.get_logger().info('Camera Capture Service Node created')

    def on_configure(self, state: LifecycleState) -> TransitionCallbackReturn:
        """Configure the node - create services and parameters"""
        self.get_logger().info('Configuring Camera Capture Service...')

        # Declare parameters
        self.declare_parameter('save_directory', self.save_dir)
        self.declare_parameter('save_images', True)
        self.declare_parameter('image_format', 'jpg')

        # Get parameters
        self.save_dir = self.get_parameter('save_directory').value
        self.save_images = self.get_parameter('save_images').value
        self.image_format = self.get_parameter('image_format').value

        # Create save directory if it doesn't exist
        if self.save_images:
            os.makedirs(self.save_dir, exist_ok=True)
            self.get_logger().info(f'Images will be saved to: {self.save_dir}')

        # Create services
        self.capture_camera_srv = self.create_service(
            Trigger,
            'capture_camera_image',
            self.capture_camera_callback
        )

        self.capture_fisheye_srv = self.create_service(
            Trigger,
            'capture_fisheye_image',
            self.capture_fisheye_callback
        )

        self.capture_both_srv = self.create_service(
            Trigger,
            'capture_both_cameras',
            self.capture_both_callback
        )

        self.get_logger().info('Services created:')
        self.get_logger().info('  - /capture_camera_image')
        self.get_logger().info('  - /capture_fisheye_image')
        self.get_logger().info('  - /capture_both_cameras')

        return TransitionCallbackReturn.SUCCESS

    def on_activate(self, state: LifecycleState) -> TransitionCallbackReturn:
        """Activate the node - start subscribing to camera topics"""
        self.get_logger().info('Activating Camera Capture Service...')

        # Create subscribers
        self.camera_sub = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.camera_callback,
            10
        )

        self.fisheye_sub = self.create_subscription(
            Image,
            '/fisheye_camera/image_raw',
            self.fisheye_callback,
            10
        )

        self.get_logger().info('Subscribed to camera topics')
        self.get_logger().info('Camera Capture Service is now ACTIVE')

        return TransitionCallbackReturn.SUCCESS

    def on_deactivate(self, state: LifecycleState) -> TransitionCallbackReturn:
        """Deactivate the node - stop processing"""
        self.get_logger().info('Deactivating Camera Capture Service...')

        # Destroy subscribers
        if self.camera_sub:
            self.destroy_subscription(self.camera_sub)
            self.camera_sub = None

        if self.fisheye_sub:
            self.destroy_subscription(self.fisheye_sub)
            self.fisheye_sub = None

        self.get_logger().info('Camera Capture Service is now INACTIVE')

        return TransitionCallbackReturn.SUCCESS

    def on_cleanup(self, state: LifecycleState) -> TransitionCallbackReturn:
        """Cleanup the node - destroy services"""
        self.get_logger().info('Cleaning up Camera Capture Service...')

        # Destroy services
        if self.capture_camera_srv:
            self.destroy_service(self.capture_camera_srv)
            self.capture_camera_srv = None

        if self.capture_fisheye_srv:
            self.destroy_service(self.capture_fisheye_srv)
            self.capture_fisheye_srv = None

        if self.capture_both_srv:
            self.destroy_service(self.capture_both_srv)
            self.capture_both_srv = None

        self.get_logger().info('Cleanup complete')

        return TransitionCallbackReturn.SUCCESS

    def on_shutdown(self, state: LifecycleState) -> TransitionCallbackReturn:
        """Shutdown the node"""
        self.get_logger().info('Shutting down Camera Capture Service...')
        return TransitionCallbackReturn.SUCCESS

    def camera_callback(self, msg):
        """Store latest camera image"""
        self.latest_camera_image = msg

    def fisheye_callback(self, msg):
        """Store latest fisheye image"""
        self.latest_fisheye_image = msg

    def save_image(self, image_msg, prefix='camera'):
        """Save image to disk and return filename"""
        if image_msg is None:
            return None

        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(image_msg, desired_encoding='bgr8')

            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            filename = f'{prefix}_{timestamp}.{self.image_format}'
            filepath = os.path.join(self.save_dir, filename)

            # Save image
            cv2.imwrite(filepath, cv_image)
            self.get_logger().info(f'Saved image: {filepath}')

            return filepath

        except Exception as e:
            self.get_logger().error(f'Failed to save image: {str(e)}')
            return None

    def capture_camera_callback(self, request, response):
        """Service callback to capture regular camera image"""
        if self.latest_camera_image is None:
            response.success = False
            response.message = 'No camera image available. Is the camera publishing?'
            self.get_logger().warn(response.message)
            return response

        if self.save_images:
            filepath = self.save_image(self.latest_camera_image, 'camera')
            if filepath:
                response.success = True
                response.message = f'Camera image captured and saved to: {filepath}'
            else:
                response.success = False
                response.message = 'Failed to save camera image'
        else:
            response.success = True
            response.message = 'Camera image captured (not saved - save_images=False)'

        self.get_logger().info(response.message)
        return response

    def capture_fisheye_callback(self, request, response):
        """Service callback to capture fisheye camera image"""
        if self.latest_fisheye_image is None:
            response.success = False
            response.message = 'No fisheye image available. Is the fisheye camera publishing?'
            self.get_logger().warn(response.message)
            return response

        if self.save_images:
            filepath = self.save_image(self.latest_fisheye_image, 'fisheye')
            if filepath:
                response.success = True
                response.message = f'Fisheye image captured and saved to: {filepath}'
            else:
                response.success = False
                response.message = 'Failed to save fisheye image'
        else:
            response.success = True
            response.message = 'Fisheye image captured (not saved - save_images=False)'

        self.get_logger().info(response.message)
        return response

    def capture_both_callback(self, request, response):
        """Service callback to capture both camera images"""
        camera_success = False
        fisheye_success = False
        messages = []

        # Capture regular camera
        if self.latest_camera_image is not None:
            if self.save_images:
                filepath = self.save_image(self.latest_camera_image, 'camera')
                if filepath:
                    camera_success = True
                    messages.append(f'Camera: {filepath}')
            else:
                camera_success = True
                messages.append('Camera image captured')
        else:
            messages.append('Camera: No image available')

        # Capture fisheye camera
        if self.latest_fisheye_image is not None:
            if self.save_images:
                filepath = self.save_image(self.latest_fisheye_image, 'fisheye')
                if filepath:
                    fisheye_success = True
                    messages.append(f'Fisheye: {filepath}')
            else:
                fisheye_success = True
                messages.append('Fisheye image captured')
        else:
            messages.append('Fisheye: No image available')

        # Set response
        response.success = camera_success and fisheye_success
        response.message = ' | '.join(messages)

        self.get_logger().info(response.message)
        return response


def main(args=None):
    rclpy.init(args=args)

    node = CameraCaptureService()

    # Configure and activate the node
    node.trigger_configure()
    node.trigger_activate()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Cleanup
        node.trigger_deactivate()
        node.trigger_cleanup()
        node.trigger_shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
