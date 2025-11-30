# ROS 2 Environment Setup and Launch Helper
# Run this script to source the environment and launch the robot

# Set execution policy for this process
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# Change to workspace directory
Set-Location C:\Users\abroc\Desktop\Robotic_Arm_Project2\med_delivery_sim

# Source ROS 2 environment
& C:\dev\ros2-windows\local_setup.ps1

# Source workspace
& install\setup.ps1

# Launch robot visualization
ros2 launch med_robot_description view_robot.launch.py
