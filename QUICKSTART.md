# Quick Reference Guide - med_delivery_sim

## 🚀 Quick Start Commands

### Build Workspace
```bash
cd ~/med_delivery_sim
colcon build --symlink-install
source install/setup.bash  # Or install\setup.ps1 on Windows
```

### Launch Options

**1. Visualize Robot (RViz only)**
```bash
ros2 launch med_robot_description view_robot.launch.py
```

**2. Full Demo with AI**
```bash
ros2 launch med_delivery_sim demo_pick_place.launch.py
```

**3. Gazebo Simulation (if available)**
```bash
ros2 launch med_robot_gazebo sim.launch.py
```

## 🎛️ Manual Control Commands

### Start Pick-and-Place
```bash
ros2 topic pub /robot_command std_msgs/msg/String "data: 'start'" --once
```

### Reset to Home
```bash
ros2 topic pub /robot_command std_msgs/msg/String "data: 'reset'" --once
```

### Stop Execution
```bash
ros2 topic pub /robot_command std_msgs/msg/String "data: 'stop'" --once
```

### Control Gripper
```bash
# Open
ros2 topic pub /gripper_command std_msgs/msg/Float64 "data: 0.04" --once

# Close
ros2 topic pub /gripper_command std_msgs/msg/Float64 "data: 0.0" --once
```

### AI Chat Commands
```bash
# Send natural language query
ros2 topic pub /user_query std_msgs/msg/String \
  "data: 'Pick up the medicine box'" --once

# Listen to AI responses
ros2 topic echo /ai_response
```

## 📊 Useful Monitoring Commands

### View Active Topics
```bash
ros2 topic list
```

### Monitor Joint States
```bash
ros2 topic echo /joint_states
```

### Check Controllers
```bash
ros2 control list_controllers
ros2 control list_hardware_interfaces
```

### View TF Tree
```bash
ros2 run tf2_tools view_frames
```

### Node Graph
```bash
ros2 run rqt_graph rqt_graph
```

## 🔍 Debugging Commands

### Check Node Status
```bash
ros2 node list
ros2 node info /pick_place_controller
```

### View Logs
```bash
ros2 topic echo /rosout
```

### Test URDF
```bash
xacro src/med_robot_description/urdf/med_robot.urdf.xacro > /tmp/robot.urdf
check_urdf /tmp/robot.urdf
```

### Validate Package
```bash
colcon test --packages-select med_robot_control
colcon test-result --verbose
```

## 🔧 Common Troubleshooting

### Rebuild Specific Package
```bash
colcon build --packages-select med_robot_control
```

### Clean Build
```bash
rm -rf build install log
colcon build
```

### Check Dependencies
```bash
rosdep install --from-paths src --ignore-src -r -y
```

## 🌐 Important Topics Reference

| Topic | Type | Publisher | Purpose |
|-------|------|-----------|---------|
| `/joint_states` | JointState | robot_state_publisher | Current positions |
| `/robot_command` | String | User/AI | Control commands |
| `/user_query` | String | User | AI queries |
| `/ai_response` | String | chat_orchestrator | AI responses |
| `/ai_command` | String | chat_orchestrator | AI plans |
| `/detected_objects` | String | perception_node | Vision results |
| `/target_pickup_pose` | PoseStamped | target_pose_estimator | Pickup target |
| `/gripper_command` | Float64 | User | Gripper control |
| `/planning_status` | String | ai_planner | Execution status |

## 📦 Package Entry Points

### med_robot_control
- `pick_place_controller` - Main state machine
- `trajectory_executor` - Trajectory planning
- `gripper_controller` - Gripper interface

### med_robot_ai
- `perception_node` - Object detection
- `target_pose_estimator` - Pose estimation
- `rl_agent` - RL inference

### ai_robot_assistant
- `chat_orchestrator` - Groq AI interface
- `ai_planner` - Action planning
- `autonomous_sequence` - Auto demo

## ⚙️ Configuration Files

- **Robot URDF**: `src/med_robot_description/urdf/med_robot.urdf.xacro`
- **RViz Config**: `src/med_robot_description/rviz/view_robot.rviz`
- **Controllers**: `src/med_robot_gazebo/config/robot_controllers.yaml`
- **Gazebo World**: `src/med_robot_gazebo/worlds/med_delivery.sdf`
- **AI Config**: `src/ai_robot_assistant/.env`

## 🎯 Key Customization Points

1. **Joint Limits**: Modify in `med_robot.urdf.xacro`
2. **Pick Poses**: Edit `pick_place_controller.py` poses dict
3. **AI Prompts**: Update `build_system_prompt()` in `chat_orchestrator.py`
4. **World Layout**: Adjust object poses in `med_delivery.sdf`
5. **Controller Gains**: Tune in `robot_controllers.yaml`

## 📝 Development Workflow

1. **Make Changes** to source files
2. **Build**: `colcon build --packages-select <package>`
3. **Source**: `source install/setup.bash`
4. **Test**: `ros2 launch ...` or `colcon test`
5. **Debug**: Check logs, use `ros2 topic echo`
6. **Iterate**: Repeat

## 🆘 Get Help

```bash
# Package help
ros2 pkg --help

# Node help
ros2 run med_robot_control pick_place_controller --help

# Launch file args
ros2 launch med_robot_description view_robot.launch.py --show-args
```

---
*For full documentation, see README.md*
