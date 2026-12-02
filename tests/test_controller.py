import unittest
from unittest.mock import Mock
import math
import rclpy
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped, Twist
from sensor_msgs.msg import LaserScan
from my_nodes.scripts.gap_finder import ReactiveFollowGap


class ControllerTest(unittest.TestCase):
    def setUp(self):
        rclpy.init()
        self.node = ReactiveFollowGap()
        self.node.drive_pub = Mock()
        self.plan = Path()
        self.plan.header.stamp = self.node.get_clock().now().to_msg()
        pose = PoseStamped()
        pose.pose.orientation.w = 1.0
        self.plan.poses = [pose]
        self.node.plan_callback(self.plan)
        self.scan = LaserScan()
        self.scan.header.stamp = self.plan.header.stamp
        self.scan.angle_min = -math.pi
        self.scan.angle_max = math.pi
        self.scan.angle_increment = math.pi / 180
        self.scan.range_max = 10.0
        self.scan.ranges = [4.0] * 360

    def tearDown(self):
        self.node.destroy_node()
        rclpy.shutdown()

    def command(self):
        self.node.drive_pub.reset_mock()
        self.node.lidar_callback(self.scan)
        return self.node.drive_pub.publish.call_args.args[0]

    def test_clear_blocked_empty_and_single_gap(self):
        self.assertGreater(self.command().linear.x, 0)
        self.scan.ranges = [0.25] * 360
        self.assertEqual(self.command(), Twist())
        self.scan.ranges = []
        self.assertEqual(self.command(), Twist())
        self.assertEqual(self.node.find_max_gap([2, 0]), (0, 0))

    def test_expired_scan_and_expired_camera(self):
        self.scan.header.stamp.sec -= 1
        self.assertEqual(self.command(), Twist())
        self.scan.header.stamp = self.node.get_clock().now().to_msg()
        self.plan.header.stamp.sec -= 1
        self.node.plan_callback(self.plan)
        self.assertEqual(self.command(), Twist())

    def test_watchdog_when_scan_stream_stops(self):
        self.assertGreater(self.command().linear.x, 0)
        self.node.scan_time -= 1_000_000_000
        self.node.watchdog()
        self.node.drive_pub.publish.assert_called_with(Twist())
