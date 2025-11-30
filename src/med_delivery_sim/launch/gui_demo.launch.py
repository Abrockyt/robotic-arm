#!/usr/bin/env python3
"""
Launch the complete Medical Delivery Robot GUI System
Includes: Robot visualization, AI chatbot, and control system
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
    Launch complete GUI system:
    - Robot visualization in RViz (embedded in GUI)
    - Medical Robot GUI with AI chatbot
    - Pick-place controller
    """
    
    pkg_description = get_package_share_directory('med_robot_description')
    
    # Launch robot visualization (RViz will be embedded in GUI)
    robot_viz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_description, 'launch', 'view_robot.launch.py')
        )
    )
    
    # Medical Robot GUI with AI Chatbot (main window)
    gui_node = Node(
        package='ai_robot_assistant',
        executable='medical_robot_gui',
        name='medical_robot_gui',
        output='screen'
    )
    
    # Pick and place controller
    pick_place_controller = Node(
        package='med_robot_control',
        executable='pick_place_controller',
        name='pick_place_controller',
        output='screen'
    )
    
    return LaunchDescription([
        robot_viz,
        gui_node,
        pick_place_controller
    ])
