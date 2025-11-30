# Build and Verification Checklist

## Pre-Build Verification

- [ ] ROS 2 Humble (or later) installed
- [ ] Workspace directory structure correct
- [ ] All package.xml files present (5 packages)
- [ ] All setup.py files present (3 Python packages)
- [ ] All CMakeLists.txt files present (2 CMake packages)

## Build Steps

### 1. Install Dependencies

```bash
# Install ROS 2 dependencies
sudo apt update
sudo apt install -y \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher-gui \
    ros-humble-xacro \
    ros-humble-rviz2 \
    ros-humble-ros2-control \
    ros-humble-ros2-controllers

# Install Python dependencies
pip install groq python-dotenv pytest
```

- [ ] ROS packages installed
- [ ] Python packages installed

### 2. Build Workspace

```bash
cd ~/med_delivery_sim  # or your workspace path
colcon build --symlink-install
```

Expected output:
```
Starting >>> med_robot_description
Starting >>> med_robot_ai
Starting >>> med_robot_control
Starting >>> ai_robot_assistant
Finished <<< med_robot_description [Xs]
Starting >>> med_robot_gazebo
Finished <<< med_robot_ai [Xs]
Finished <<< med_robot_control [Xs]
Finished <<< ai_robot_assistant [Xs]
Finished <<< med_robot_gazebo [Xs]

Summary: 5 packages finished
```

- [ ] Build completed without errors
- [ ] All 5 packages built successfully
- [ ] `install/` directory created
- [ ] `build/` directory created

### 3. Source Workspace

```bash
# Linux/macOS
source install/setup.bash

# Windows PowerShell
. install\setup.ps1
```

- [ ] Workspace sourced successfully
- [ ] No error messages

### 4. Verify Packages

```bash
# List installed packages
ros2 pkg list | grep med_robot
ros2 pkg list | grep ai_robot
```

Expected output:
```
ai_robot_assistant
med_robot_ai
med_robot_control
med_robot_description
med_robot_gazebo
```

- [ ] All 5 packages listed
- [ ] Package names match exactly

### 5. Verify Executables

```bash
# Check control nodes
ros2 run med_robot_control pick_place_controller --help
ros2 run med_robot_control trajectory_executor --help
ros2 run med_robot_control gripper_controller --help

# Check AI nodes
ros2 run med_robot_ai perception_node --help
ros2 run med_robot_ai target_pose_estimator --help
ros2 run med_robot_ai rl_agent --help

# Check assistant nodes
ros2 run ai_robot_assistant chat_orchestrator --help
ros2 run ai_robot_assistant ai_planner --help
ros2 run ai_robot_assistant autonomous_sequence --help
```

- [ ] All executables found
- [ ] No import errors

### 6. Verify Launch Files

```bash
# Check launch files exist
ros2 launch med_robot_description view_robot.launch.py --show-args
ros2 launch med_delivery_sim demo_pick_place.launch.py --show-args
```

- [ ] Launch files found
- [ ] Arguments displayed correctly

### 7. Test URDF

```bash
# Process URDF
xacro src/med_robot_description/urdf/med_robot.urdf.xacro > /tmp/robot.urdf

# Check URDF (if check_urdf is installed)
check_urdf /tmp/robot.urdf
```

Expected: "robot name is: med_robot" and no errors

- [ ] URDF processes without errors
- [ ] All joints defined
- [ ] All links defined

## Runtime Verification

### Test 1: RViz Visualization

```bash
ros2 launch med_robot_description view_robot.launch.py
```

- [ ] RViz window opens
- [ ] Robot model visible
- [ ] Joint State Publisher GUI appears
- [ ] Moving sliders moves robot
- [ ] TF frames visible
- [ ] No error messages

### Test 2: Individual Nodes

```bash
# Terminal 1: Robot state publisher
ros2 run robot_state_publisher robot_state_publisher \
    --ros-args -p robot_description:="$(xacro src/med_robot_description/urdf/med_robot.urdf.xacro)"

# Terminal 2: Joint state publisher
ros2 run joint_state_publisher_gui joint_state_publisher_gui

# Terminal 3: Check topics
ros2 topic list
ros2 topic echo /joint_states
```

- [ ] Topics published
- [ ] Joint states updating
- [ ] TF broadcasting

### Test 3: Control Nodes

```bash
# Launch demo (without autonomous sequence if desired)
ros2 launch med_delivery_sim demo_pick_place.launch.py

# In another terminal, send command
ros2 topic pub /robot_command std_msgs/msg/String "data: 'start'" --once
```

- [ ] All nodes start
- [ ] No crash or error
- [ ] Command received
- [ ] State machine responds

### Test 4: AI Assistant

```bash
# Ensure .env is configured
cat src/ai_robot_assistant/.env

# Run chat orchestrator
ros2 run ai_robot_assistant chat_orchestrator

# In another terminal
ros2 topic pub /user_query std_msgs/msg/String \
    "data: 'Pick up the medicine'" --once

# Listen for response
ros2 topic echo /ai_response
```

- [ ] Chat orchestrator starts
- [ ] Query received
- [ ] Response generated (Groq or demo mode)
- [ ] No API errors (if key configured)

### Test 5: Topic Communication

```bash
# List all topics
ros2 topic list

# Expected topics:
# /joint_states
# /robot_description
# /robot_command
# /user_query
# /ai_response
# /ai_command
# /detected_objects
# /target_pickup_pose
# /gripper_command
# ... and others
```

- [ ] All expected topics present
- [ ] Topics have correct types
- [ ] Publishers and subscribers connected

## Test Execution

```bash
# Run all tests
colcon test

# View results
colcon test-result --verbose
```

Expected:
- [ ] All basic import tests pass
- [ ] No critical test failures

## Common Issues and Solutions

### Issue: "Package not found"
**Solution**: 
```bash
source install/setup.bash
colcon list
```

### Issue: "xacro: command not found"
**Solution**:
```bash
sudo apt install ros-humble-xacro
```

### Issue: "ModuleNotFoundError: No module named 'groq'"
**Solution**:
```bash
pip install groq
```

### Issue: "Controllers not loading"
**Solution**: This is expected if Gazebo is not running. Controllers only load in Gazebo simulation.

### Issue: "Build fails with CMake errors"
**Solution**:
```bash
colcon build --packages-select <package_name> --cmake-clean-cache
```

### Issue: ".env file not found" warning
**Solution**: This is normal. Copy `.env.example`:
```bash
cd src/ai_robot_assistant
cp .env.example .env
# Edit .env to add your Groq API key
```

## Final Checklist

Before considering the workspace ready:

- [ ] All packages build successfully
- [ ] URDF visualizes correctly in RViz
- [ ] Joint state publisher works
- [ ] Control nodes start without errors
- [ ] AI nodes start and respond to queries
- [ ] Topics are published and subscribed correctly
- [ ] Launch files work as expected
- [ ] Tests pass (at least import tests)
- [ ] Documentation is accessible (README.md)

## Performance Baseline

After successful build, document:

- Build time: _______ seconds
- Number of warnings: _______
- Test pass rate: _______ %
- RViz startup time: _______ seconds

## Next Steps

After verification:

1. **Customize**: Modify robot parameters, waypoints, AI prompts
2. **Extend**: Add computer vision, RL models, new behaviors
3. **Integrate**: Connect to real hardware (if available)
4. **Document**: Record your changes and improvements

## Support

If issues persist:
1. Check `log/latest_build/` for detailed error logs
2. Review README.md troubleshooting section
3. Verify ROS 2 installation: `ros2 doctor`
4. Check environment: `printenv | grep ROS`

---

**Build Date**: _____________
**ROS 2 Version**: _____________
**Platform**: _____________
**Status**: [ ] PASS  [ ] FAIL
