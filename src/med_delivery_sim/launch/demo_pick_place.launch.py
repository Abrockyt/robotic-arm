#!/usr/bin/env python3
"""
Demo Pick and Place Launch File
Launches the complete system for automated pick-and-place demonstration with AI assistance
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    Launch the complete demo with:
    - Robot in RViz (or Gazebo if available)
    - Control nodes
    - AI perception and planning
    - Chat orchestrator
    - Autonomous sequence executor
    """
    
    pkg_description = get_package_share_directory('med_robot_description')
    pkg_control = get_package_share_directory('med_robot_control')
    
    # Arguments
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time'
    )
    
    # Launch robot visualization
    robot_viz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_description, 'launch', 'view_robot.launch.py')
        ),
        launch_arguments={'use_sim_time': LaunchConfiguration('use_sim_time')}.items()
    )
    
    # Control nodes
    pick_place_controller = Node(
        package='med_robot_control',
        executable='pick_place_controller',
        name='pick_place_controller',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    trajectory_executor = Node(
        package='med_robot_control',
        executable='trajectory_executor',
        name='trajectory_executor',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    gripper_controller = Node(
        package='med_robot_control',
        executable='gripper_controller',
        name='gripper_controller',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    # AI nodes
    perception_node = Node(
        package='med_robot_ai',
        executable='perception_node',
        name='perception_node',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    target_pose_estimator = Node(
        package='med_robot_ai',
        executable='target_pose_estimator',
        name='target_pose_estimator',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    rl_agent = Node(
        package='med_robot_ai',
        executable='rl_agent',
        name='rl_agent',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    # AI Assistant nodes
    chat_orchestrator = Node(
        package='ai_robot_assistant',
        executable='chat_orchestrator',
        name='chat_orchestrator',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    ai_planner = Node(
        package='ai_robot_assistant',
        executable='ai_planner',
        name='ai_planner',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    # Autonomous sequence (optional - comment out if you want manual control)
    autonomous_sequence = Node(
        package='ai_robot_assistant',
        executable='autonomous_sequence',
        name='autonomous_sequence',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        robot_viz,
        pick_place_controller,
        trajectory_executor,
        gripper_controller,
        perception_node,
        target_pose_estimator,
        rl_agent,
        chat_orchestrator,
        ai_planner,
        autonomous_sequence,
    ])
