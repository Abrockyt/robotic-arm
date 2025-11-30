"""
Unit tests for med_robot_description package
"""
import pytest
import os
from ament_index_python.packages import get_package_share_directory


def test_urdf_exists():
    """Test that URDF file exists"""
    pkg_dir = get_package_share_directory('med_robot_description')
    urdf_file = os.path.join(pkg_dir, 'urdf', 'med_robot.urdf.xacro')
    assert os.path.exists(urdf_file), f"URDF file not found: {urdf_file}"


def test_rviz_config_exists():
    """Test that RViz config exists"""
    pkg_dir = get_package_share_directory('med_robot_description')
    rviz_file = os.path.join(pkg_dir, 'rviz', 'view_robot.rviz')
    assert os.path.exists(rviz_file), f"RViz config not found: {rviz_file}"


def test_launch_file_exists():
    """Test that launch file exists"""
    pkg_dir = get_package_share_directory('med_robot_description')
    launch_file = os.path.join(pkg_dir, 'launch', 'view_robot.launch.py')
    assert os.path.exists(launch_file), f"Launch file not found: {launch_file}"


# TODO: Add tests for URDF validation using xacro and robot_state_publisher
# TODO: Add tests for joint limits verification
# TODO: Add tests for collision geometry
