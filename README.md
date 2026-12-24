# Medical Delivery Simulation (med_delivery_sim)

A complete ROS 2 robotics simulation workspace featuring a 4-DOF robotic arm with AI-powered assistance for automated medicine pick-and-place operations.

## 🎯 Overview

This workspace demonstrates:
- **Robot Description**: 4-DOF robotic arm with two-finger gripper (URDF/Xacro)
- **Simulation**: Gazebo Ignition world with workspace, medicine shelf, and delivery platform
- **Control**: State machine-based pick-and-place controller with trajectory execution
- **AI Vision**: Placeholder perception and ML pipeline for autonomous decision-making
- **AI Chatbot**: Groq API integration for natural language robot control
- **Autonomous Operation**: AI-driven workflow for automated task execution

## 📦 Package Structure

```
med_delivery_sim/
├── src/
│   ├── med_robot_description/     # URDF/Xacro, RViz configs
│   ├── med_robot_gazebo/          # Gazebo world, models, controllers
│   ├── med_robot_control/         # Pick-place controller, trajectory execution
│   ├── med_robot_ai/              # Perception, pose estimation, RL agent
│   └── ai_robot_assistant/        # Groq chatbot, AI planner, autonomous sequence
└── launch/                        # Top-level launch files
```

### Package Details

#### 1. `med_robot_description`
- **URDF/Xacro**: 4-DOF arm with realistic joint limits, inertias, and materials
- **Joints**: 4 revolute joints + 2 prismatic gripper joints
- **Features**: End effector frame, modular macros, RViz visualization
- **Files**:
  - `urdf/med_robot.urdf.xacro` - Robot description
  - `rviz/view_robot.rviz` - RViz configuration
  - `launch/view_robot.launch.py` - Visualization launch file

#### 2. `med_robot_gazebo`
- **World**: Complete simulation environment with table, shelf, medicine box, delivery platform
- **Sensors**: Camera on end effector, lighting
- **Controllers**: ros2_control integration, joint trajectory controller, gripper controller
- **Files**:
  - `worlds/med_delivery.sdf` - Gazebo world
  - `models/med_robot_gazebo.urdf.xacro` - Gazebo-specific robot model
  - `config/robot_controllers.yaml` - Controller configuration
  - `launch/sim.launch.py` - Simulation launch file

#### 3. `med_robot_control`
- **State Machine**: 9-state FSM for pick-and-place operations
- **Trajectory Executor**: Multi-waypoint trajectory execution
- **Gripper Control**: Simple gripper interface
- **Nodes**:
  - `pick_place_controller.py` - Main state machine controller
  - `trajectory_executor.py` - Trajectory planning and execution
  - `gripper_controller.py` - Gripper control interface

#### 4. `med_robot_ai`
- **Perception**: Camera and sensor processing (placeholder for CV/ML)
- **Pose Estimation**: Target pose calculation for manipulation
- **RL Agent**: Reinforcement learning integration (placeholder)
- **Nodes**:
  - `perception_node.py` - Object detection and scene understanding
  - `target_pose_estimator.py` - Manipulation pose estimation
  - `rl_agent.py` - RL policy inference

#### 5. `ai_robot_assistant`
- **Chat Orchestrator**: Groq API integration for natural language understanding
- **AI Planner**: Converts AI responses to robot commands
- **Autonomous Sequence**: Automated task execution using AI guidance
- **Nodes**:
  - `chat_orchestrator.py` - Groq API chatbot interface
  - `ai_planner.py` - Action planning and execution
  - `autonomous_sequence.py` - Autonomous task demonstration

## 🚀 Getting Started

### Prerequisites

- **ROS 2 Humble** (or later)
- **Gazebo Ignition** (Garden or later)
- **Python 3.8+**
- **Dependencies**:
  ```bash
  sudo apt install ros-humble-robot-state-publisher \
                   ros-humble-joint-state-publisher-gui \
                   ros-humble-xacro \
                   ros-humble-rviz2 \
                   ros-humble-gazebo-ros-pkgs \
                   ros-humble-ros2-control \
                   ros-humble-ros2-controllers
  ```

### Python Dependencies

```bash
pip install groq python-dotenv
```

### Building the Workspace

1. **Clone or navigate to the workspace**:
   ```bash
   cd ~/med_delivery_sim
   ```

2. **Build all packages**:
   ```bash
   colcon build --symlink-install
   ```

3. **Source the workspace**:
   ```bash
   # On Linux:
   source install/setup.bash
   
   # On Windows (PowerShell):
   . install\setup.ps1
   ```

### Configuration

#### Setting up Groq API (for AI Assistant)

1. **Obtain API Key**:
   - Visit [https://console.groq.com](https://console.groq.com)
   - Sign up or log in
   - Navigate to API Keys section
   - Create a new API key

2. **Configure Environment**:
   ```bash
   cd src/ai_robot_assistant
   cp .env.example .env
   # Edit .env and add your API key:
   # GROQ_API_KEY=your_actual_key_here
   ```

3. **Optional Settings** (in `.env`):
   - `GROQ_MODEL`: Model selection (default: llama-3.3-70b-versatile)
   - `GROQ_TEMPERATURE`: Response creativity (0.0-1.0, default: 0.7)

**Note**: The system works without Groq API in demo mode with mock responses.

## 🎮 Running the Simulation

### Option 1: RViz Visualization (No Gazebo)

Visualize the robot model with joint state control:

```bash
ros2 launch med_robot_description view_robot.launch.py
```

Use the Joint State Publisher GUI to manually control joints.

### Option 2: Full Gazebo Simulation

Launch complete Gazebo environment (requires Gazebo Ignition):

```bash
ros2 launch med_robot_gazebo sim.launch.py
```

This starts:
- Gazebo world with table, shelf, medicine box, delivery platform
- Robot with ros2_control integration
- Joint and gripper controllers
- Camera sensor

### Option 3: Complete Demo with AI

Run the full autonomous pick-and-place demonstration:

```bash
ros2 launch med_delivery_sim demo_pick_place.launch.py
```

This launches:
- Robot visualization (RViz)
- All control nodes
- AI perception and planning
- Groq chatbot orchestrator
- Autonomous sequence executor

The robot will automatically:
1. Receive natural language command from autonomous sequence
2. Process through Groq AI for understanding
3. Generate action plan via AI planner
4. Execute pick-and-place state machine
5. Pick medicine box from shelf
6. Place on green delivery platform
7. Return to home position

## 🔧 Manual Control

### Trigger Pick-and-Place Manually

```bash
# In one terminal, launch the demo
ros2 launch med_delivery_sim demo_pick_place.launch.py

# In another terminal, send command
ros2 topic pub /robot_command std_msgs/msg/String "data: 'start'" --once
```

### Use AI Chat Interface

```bash
# Send natural language query
ros2 topic pub /user_query std_msgs/msg/String \
  "data: 'Please pick up the medicine and deliver it to the green platform'" --once

# Listen to AI response
ros2 topic echo /ai_response
```

### Control Gripper

```bash
# Open gripper
ros2 topic pub /gripper_command std_msgs/msg/Float64 "data: 0.04" --once

# Close gripper
ros2 topic pub /gripper_command std_msgs/msg/Float64 "data: 0.0" --once
```

## 🧪 Testing

Run unit tests for each package:

```bash
# Test all packages
colcon test

# Test specific package
colcon test --packages-select med_robot_control

# View test results
colcon test-result --verbose
```

## 📊 ROS 2 Topics

### Published Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/robot_description` | `std_msgs/String` | Robot URDF |
| `/joint_states` | `sensor_msgs/JointState` | Current joint positions |
| `/robot/camera/image_raw` | `sensor_msgs/Image` | Camera feed |
| `/detected_objects` | `std_msgs/String` | Detected objects |
| `/target_pickup_pose` | `geometry_msgs/PoseStamped` | Pickup target |
| `/target_delivery_pose` | `geometry_msgs/PoseStamped` | Delivery target |
| `/ai_response` | `std_msgs/String` | AI chatbot responses |
| `/ai_command` | `std_msgs/String` | AI-generated commands |
| `/planning_status` | `std_msgs/String` | Planner status |

### Subscribed Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/robot_command` | `std_msgs/String` | Control commands |
| `/user_query` | `std_msgs/String` | Natural language queries |
| `/gripper_command` | `std_msgs/Float64` | Gripper position |

## 🤖 AI Chatbot Workflow

The AI assistant follows this flow:

1. **User Query** → Published to `/user_query`
2. **Chat Orchestrator** → Processes query with Groq API
   - Builds context with robot status
   - Generates natural language response
   - Extracts action plan from AI response
3. **AI Response** → Published to `/ai_response` (user feedback)
4. **AI Command** → Published to `/ai_command` (action plan)
5. **AI Planner** → Converts plan to robot commands
   - Maps high-level actions to ROS commands
   - Publishes to `/robot_command`
6. **Pick-Place Controller** → Executes state machine
7. **Status Updates** → Published to `/planning_status`

### Example AI Interaction

**User**: "Pick medicine and place on green platform"

**AI Response**: "I'll help you pick the medicine box from the shelf and place it on the delivery platform. Starting the pick-and-place sequence now."

**Generated Plan**:
```json
{
  "action": "pick_and_place",
  "parameters": {},
  "steps": [
    "Move to pickup position",
    "Lower to box",
    "Close gripper",
    "Lift box",
    "Move to delivery",
    "Lower to platform",
    "Open gripper",
    "Return home"
  ]
}
```

## 🛠️ Customization Points

### Robot Configuration

**Joint Limits** (`med_robot_description/urdf/med_robot.urdf.xacro`):
```xml
<!-- Modify joint limits -->
<limit lower="${-pi}" upper="${pi}" effort="50.0" velocity="2.0"/>
```

**Link Dimensions** (same file):
```xml
<!-- Adjust link sizes -->
<xacro:property name="link1_length" value="0.3"/>
```

### Pick-Place Poses

**Waypoints** (`med_robot_control/med_robot_control/pick_place_controller.py`):
```python
self.poses = {
    'home': [0.0, 0.0, 0.0, 0.0],
    'pickup_approach': [1.2, -0.5, 0.3, 0.0],  # Customize these
    'pickup_grasp': [1.2, -0.7, 0.5, 0.0],
    # ... add more poses
}
```

### AI Behavior

**System Prompt** (`ai_robot_assistant/chat_orchestrator.py`):
```python
def build_system_prompt(self):
    # Modify AI personality and capabilities here
    return f"""You are an AI assistant for..."""
```

**Action Mapping** (`ai_robot_assistant/ai_planner.py`):
```python
self.action_map = {
    'pick_and_place': self.execute_pick_and_place,
    'custom_action': self.execute_custom,  # Add custom actions
}
```

### Gazebo World

**Object Positions** (`med_robot_gazebo/worlds/med_delivery.sdf`):
```xml
<!-- Move medicine box -->
<model name="medicine_box">
  <pose>0.5 0.3 0.585 0 0 0</pose>  <!-- Modify X Y Z coordinates -->
```

## 📈 Extending the System

### Add Computer Vision

In `med_robot_ai/perception_node.py`:
```python
def camera_callback(self, msg):
    # TODO: Add OpenCV/PyTorch processing
    from cv_bridge import CvBridge
    bridge = CvBridge()
    cv_image = bridge.imgmsg_to_cv2(msg, "bgr8")
    # Run YOLO, segmentation, etc.
```

### Integrate RL Model

In `med_robot_ai/rl_agent.py`:
```python
def load_policy(self, model_path):
    import torch
    self.policy = torch.load(model_path)
    self.policy.eval()
```

### Add More Robot Actions

1. Define action in `ai_planner.py`:
```python
def execute_custom_action(self, parameters):
    # Your implementation
    pass
```

2. Add to action map:
```python
self.action_map['custom_action'] = self.execute_custom_action
```

3. Update AI system prompt to include new capability

## 🐛 Troubleshooting

### Common Issues

**1. Controllers not starting**
```bash
# Check controller manager
ros2 control list_controllers

# Manually load controllers
ros2 control load_controller --set-state active arm_controller
```

**2. Gazebo not launching**
```bash
# Verify Gazebo Ignition installation
gz sim --version

# Try launching Gazebo separately
gz sim worlds/med_delivery.sdf
```

**3. Groq API errors**
- Verify API key in `.env`
- Check internet connection
- System works in demo mode without API

**4. Joint states not publishing**
```bash
# Check joint_state_broadcaster
ros2 topic echo /joint_states

# Verify robot_state_publisher
ros2 node info /robot_state_publisher
```

**5. Build errors**
```bash
# Clean and rebuild
colcon build --packages-select <package_name> --cmake-clean-cache
```

## 📚 Additional Resources

- [ROS 2 Documentation](https://docs.ros.org/en/humble/)
- [Gazebo Ignition Guide](https://gazebosim.org/docs)
- [ros2_control](https://control.ros.org/)
- [Groq API Documentation](https://console.groq.com/docs)
- [URDF Tutorial](https://docs.ros.org/en/humble/Tutorials/Intermediate/URDF/URDF-Main.html)

## 🤝 Contributing

To extend this workspace:
1. Add new packages in `src/`
2. Update dependencies in `package.xml`
3. Add tests in `test/` directories
4. Update this README with new features

## 📝 License

Apache 2.0

## 👥 Maintainers

Robot Developer <user@example.com>

---

**Built with ROS 2 Humble | Powered by Groq AI | Simulated in Gazebo Ignition**
