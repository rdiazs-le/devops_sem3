import json
import math
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from prometheus_client import Counter, Gauge, Histogram, start_http_server

from .robot_controller import command_is_valid

MESSAGES = Counter('ros2_messages_total', 'ROS 2 messages received', ['topic'])
LINEAR_VELOCITY = Gauge('ros2_linear_velocity_mps', 'Latest finite linear velocity requested')
ANGULAR_VELOCITY = Gauge('ros2_angular_velocity_radps', 'Latest finite angular velocity requested')
INVALID_COMMANDS = Counter('ros2_invalid_commands_total', 'Invalid commands received')
LAST_MESSAGE = Gauge('ros2_last_message_timestamp_seconds', 'Unix time of the last command received')
CALLBACK_DURATION = Histogram(
    'ros2_callback_duration_seconds',
    'Time spent processing a command callback',
    # Submillisecond resolution, up to the normal 100 ms publishing interval.
    buckets=(0.0001, 0.00025, 0.0005, 0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1),
)
BATTERY = Gauge('ros2_robot_battery_percent', 'Latest valid battery percentage')
ROBOT_ERRORS = Counter('ros2_robot_errors_total', 'Observed increases in controller errors')


class RobotMonitor(Node):
    def __init__(self):
        super().__init__('robot_monitor')
        self.previous_errors = None
        self.command_subscription = self.create_subscription(Twist, '/cmd_vel', self.command_callback, 10)
        self.status_subscription = self.create_subscription(String, '/robot/status', self.status_callback, 10)
        MESSAGES.labels(topic='/cmd_vel')
        MESSAGES.labels(topic='/robot/status')
        # NaN indica que aún no hay una medición. Cero es un valor válido.
        for metric in (LINEAR_VELOCITY, ANGULAR_VELOCITY, LAST_MESSAGE, BATTERY):
            metric.set(math.nan)
        start_http_server(8000, addr='127.0.0.1')
        self.get_logger().info('Exporter listening on localhost:8000')

    def command_callback(self, msg):
        with CALLBACK_DURATION.time():
            MESSAGES.labels(topic='/cmd_vel').inc()
            LAST_MESSAGE.set(time.time())
            linear, angular = msg.linear.x, msg.angular.z
            if math.isfinite(linear):
                LINEAR_VELOCITY.set(linear)
            if math.isfinite(angular):
                ANGULAR_VELOCITY.set(angular)
            if not command_is_valid(linear, angular):
                INVALID_COMMANDS.inc()

    def status_callback(self, msg):
        MESSAGES.labels(topic='/robot/status').inc()
        try:
            status = json.loads(msg.data)
        except (ValueError, RecursionError):
            return
        if not isinstance(status, dict):
            return

        battery = status.get('battery')
        errors = status.get('errors')
        if type(battery) not in (int, float) or not 0 <= battery <= 100:
            return
        if type(errors) is not int or errors < 0:
            return

        previous = self.previous_errors
        # Una bajada indica un reinicio. El valor actual cuenta desde cero.
        new_errors = errors - previous if previous is not None and errors >= previous else errors
        try:
            increment = float(new_errors)
        except OverflowError:
            return

        BATTERY.set(battery)
        # La primera muestra establece la referencia del contador del controlador.
        if previous is not None:
            ROBOT_ERRORS.inc(increment)
        self.previous_errors = errors


def main(args=None):
    rclpy.init(args=args)
    node = RobotMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
