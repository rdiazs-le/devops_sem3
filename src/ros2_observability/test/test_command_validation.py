import pytest
import rclpy
from geometry_msgs.msg import Twist
from rclpy.signals import SignalHandlerOptions

from ros2_observability.robot_controller import RobotController


@pytest.fixture
def controller(monkeypatch):
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'OFF')
    monkeypatch.delenv('ROS_LOCALHOST_ONLY', raising=False)
    monkeypatch.delenv('ROS_STATIC_PEERS', raising=False)
    rclpy.init(args=[], domain_id=87, signal_handler_options=SignalHandlerOptions.NO)
    try:
        node = RobotController()
        try:
            yield node
        finally:
            node.destroy_node()
    finally:
        rclpy.shutdown()


@pytest.mark.parametrize(('linear', 'angular', 'expected_errors'), [
    pytest.param(0.3, 0.1, 0, id='normal'),
    pytest.param(2.0, 0.0, 1, id='experimento-e2'),
    pytest.param(-1.0, 2.0, 0, id='limites-inclusivos'),
    pytest.param(1.0, -2.0, 0, id='limites-inclusivos-signos-opuestos'),
    pytest.param(-1.01, 0.0, 1, id='velocidad-lineal-negativa-fuera-de-rango'),
    pytest.param(0.0, -2.01, 1, id='velocidad-angular-negativa-fuera-de-rango'),
    pytest.param(float('nan'), 0.0, 1, id='velocidad-lineal-no-finita'),
    pytest.param(0.0, float('inf'), 1, id='velocidad-angular-no-finita'),
])
def test_command_error_count(controller, linear, angular, expected_errors):
    command = Twist()
    command.linear.x = linear
    command.angular.z = angular

    errors_before = controller.errors
    controller.command_callback(command)

    assert controller.errors - errors_before == expected_errors
