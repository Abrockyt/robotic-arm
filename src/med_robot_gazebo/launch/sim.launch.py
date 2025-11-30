#!/usr/bin/env python3
"""
Launch Gazebo simulation with medical delivery robot
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # Get package directories
    pkg_gazebo = get_package_share_directory('med_robot_gazebo')
    pkg_description = get_package_share_directory('med_robot_description')
    
    # Paths
    world_file = os.path.join(pkg_gazebo, 'worlds', 'med_delivery.sdf')
    robot_urdf = os.path.join(pkg_gazebo, 'models', 'med_robot_gazebo.urdf.xacro')
    controllers_config = os.path.join(pkg_gazebo, 'config', 'robot_controllers.yaml')
    
    # Launch arguments
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation time'
    )
    
    # Process robot description
    robot_description_content = ParameterValue(
        Command(['xacro ', robot_urdf]),
        value_type=str
    )
    
    # Start Gazebo server
    gazebo_server = ExecuteProcess(
        cmd=['gz', 'sim', '-r', '-s', world_file],
        output='screen'
    )
    
    # Start Gazebo client (GUI)
    gazebo_client = ExecuteProcess(
        cmd=['gz', 'sim', '-g'],
        output='screen'
    )
    
    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Spawn robot in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'med_robot',
            '-topic', '/robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.55',
        ],
        output='screen'
    )
    
    # Controller Manager
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[controllers_config, {'use_sim_time': LaunchConfiguration('use_sim_time')}],
        output='screen'
    )
    
    # Spawn controllers
    spawn_joint_state_broadcaster = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'joint_state_broadcaster'],
        output='screen'
    )
    
    spawn_arm_controller = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'arm_controller'],
        output='screen'
    )
    
    spawn_gripper_controller = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'gripper_controller'],
        output='screen'
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        gazebo_server,
        gazebo_client,
        robot_state_publisher,
        spawn_robot,
        controller_manager,
        spawn_joint_state_broadcaster,
        spawn_arm_controller,
        spawn_gripper_controller,
    ])
