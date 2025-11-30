#!/usr/bin/env python3
"""
Direct launcher for robot visualization - bypasses ros2 CLI
"""
import sys
import os

print("=" * 60)
print("  Direct Python Launch - Robot Visualization")
print("=" * 60)
print()

# Check environment
ament_prefix = os.environ.get('AMENT_PREFIX_PATH', '')
print(f"AMENT_PREFIX_PATH: {ament_prefix}")
print()

try:
    # Import launch system
    from launch import LaunchService
    from launch.launch_description_sources import PythonLaunchDescriptionSource
    from ament_index_python.packages import get_package_share_directory
    
    print("[1/3] Finding launch file...")
    pkg_dir = get_package_share_directory('med_robot_description')
    launch_file = os.path.join(pkg_dir, 'launch', 'view_robot.launch.py')
    
    if not os.path.exists(launch_file):
        print(f"ERROR: Launch file not found: {launch_file}")
        input("Press Enter to exit...")
        sys.exit(1)
    
    print(f"✓ Found: {launch_file}")
    print()
    
    print("[2/3] Loading launch description...")
    # Import the launch file directly
    sys.path.insert(0, os.path.dirname(launch_file))
    import importlib.util
    spec = importlib.util.spec_from_file_location("launch_file", launch_file)
    launch_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launch_module)
    
    print("✓ Launch description loaded")
    print()
    
    print("[3/3] Starting launch service...")
    print()
    print("Opening RViz with robot model...")
    print("(Use joint_state_publisher_gui to move the robot)")
    print()
    
    # Create and run launch service
    ls = LaunchService()
    ls.include_launch_description(launch_module.generate_launch_description())
    
    return_code = ls.run()
    
    print()
    if return_code == 0:
        print("✓ Launch completed successfully")
    else:
        print(f"Launch exited with code: {return_code}")
    
except ImportError as e:
    print(f"ERROR: Failed to import required modules: {e}")
    print()
    print("Make sure ROS 2 environment is sourced:")
    print("  call C:\\dev\\ros2-windows\\local_setup.bat")
    input("Press Enter to exit...")
    sys.exit(1)
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")
    sys.exit(1)

print()
input("Press Enter to exit...")
