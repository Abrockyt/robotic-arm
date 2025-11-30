"""
Unit tests for med_robot_control package
"""
import pytest
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


@pytest.fixture
def ros_context():
    """Initialize ROS context for tests"""
    rclpy.init()
    yield
    rclpy.shutdown()


def test_pick_place_controller_imports():
    """Test that pick_place_controller module can be imported"""
    try:
        from med_robot_control import pick_place_controller
        assert True
    except ImportError:
        pytest.fail("Failed to import pick_place_controller")


def test_trajectory_executor_imports():
    """Test that trajectory_executor module can be imported"""
    try:
        from med_robot_control import trajectory_executor
        assert True
    except ImportError:
        pytest.fail("Failed to import trajectory_executor")


def test_gripper_controller_imports():
    """Test that gripper_controller module can be imported"""
    try:
        from med_robot_control import gripper_controller
        assert True
    except ImportError:
        pytest.fail("Failed to import gripper_controller")


# TODO: Add integration tests for controller action clients
# TODO: Add tests for state machine transitions
# TODO: Add tests for trajectory generation
