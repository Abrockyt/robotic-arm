# Project Structure and File Organization

## Complete Directory Tree

```
med_delivery_sim/
├── README.md                          # Main documentation
├── QUICKSTART.md                      # Quick reference guide
├── requirements.txt                   # Python dependencies
├── setup_workspace.sh                 # Linux setup script
├── setup_workspace.bat                # Windows setup script
├── .gitignore                         # Git ignore rules
│
├── docs/
│   └── AI_CHATBOT_GUIDE.md           # Detailed AI chatbot documentation
│
├── launch/
│   └── demo_pick_place.launch.py     # Complete demo launch file
│
├── src/
│   ├── med_robot_description/         # Robot URDF and visualization
│   │   ├── package.xml
│   │   ├── CMakeLists.txt
│   │   ├── urdf/
│   │   │   └── med_robot.urdf.xacro  # 4-DOF robot description
│   │   ├── rviz/
│   │   │   └── view_robot.rviz       # RViz configuration
│   │   ├── launch/
│   │   │   └── view_robot.launch.py  # Visualization launch
│   │   └── test/
│   │       └── test_description.py   # Unit tests
│   │
│   ├── med_robot_gazebo/              # Simulation environment
│   │   ├── package.xml
│   │   ├── CMakeLists.txt
│   │   ├── worlds/
│   │   │   └── med_delivery.sdf      # Gazebo world definition
│   │   ├── models/
│   │   │   └── med_robot_gazebo.urdf.xacro  # Gazebo robot model
│   │   ├── config/
│   │   │   └── robot_controllers.yaml       # Controller settings
│   │   └── launch/
│   │       └── sim.launch.py         # Gazebo simulation launch
│   │
│   ├── med_robot_control/             # Control and motion planning
│   │   ├── package.xml
│   │   ├── setup.py
│   │   ├── setup.cfg
│   │   ├── med_robot_control/
│   │   │   ├── __init__.py
│   │   │   ├── pick_place_controller.py    # State machine controller
│   │   │   ├── trajectory_executor.py      # Trajectory execution
│   │   │   └── gripper_controller.py       # Gripper control
│   │   └── test/
│   │       └── test_control.py       # Unit tests
│   │
│   ├── med_robot_ai/                  # AI/ML pipeline
│   │   ├── package.xml
│   │   ├── setup.py
│   │   ├── setup.cfg
│   │   ├── med_robot_ai/
│   │   │   ├── __init__.py
│   │   │   ├── perception_node.py    # Object detection
│   │   │   ├── target_pose_estimator.py   # Pose estimation
│   │   │   └── rl_agent.py           # RL policy (placeholder)
│   │   └── test/
│   │       └── test_ai.py            # Unit tests
│   │
│   └── ai_robot_assistant/            # Groq AI chatbot
│       ├── package.xml
│       ├── setup.py
│       ├── setup.cfg
│       ├── .env.example               # Environment config template
│       ├── ai_robot_assistant/
│       │   ├── __init__.py
│       │   ├── chat_orchestrator.py  # Groq API integration
│       │   ├── ai_planner.py         # Action planning
│       │   └── autonomous_sequence.py # Auto demo
│       └── test/
│           └── test_assistant.py     # Unit tests
│
├── build/                             # Build artifacts (generated)
├── install/                           # Install space (generated)
└── log/                               # Build/runtime logs (generated)
```

## File Descriptions

### Root Level Files

| File | Purpose |
|------|---------|
| `README.md` | Comprehensive documentation with setup, usage, and customization |
| `QUICKSTART.md` | Quick reference for common commands and workflows |
| `requirements.txt` | Python package dependencies (non-ROS) |
| `setup_workspace.sh` | Automated setup script for Linux/macOS |
| `setup_workspace.bat` | Automated setup script for Windows |
| `.gitignore` | Git version control ignore rules |

### Documentation (`docs/`)

| File | Purpose |
|------|---------|
| `AI_CHATBOT_GUIDE.md` | In-depth guide for Groq AI integration |

### Launch Files (`launch/`)

| File | Purpose |
|------|---------|
| `demo_pick_place.launch.py` | Launches complete system with all nodes |

### Package: med_robot_description

**Purpose**: Robot model definition and visualization

| File | Content |
|------|---------|
| `urdf/med_robot.urdf.xacro` | Complete robot URDF with:<br>- 4 revolute arm joints<br>- 2 prismatic gripper joints<br>- Realistic inertias and limits<br>- Material definitions |
| `rviz/view_robot.rviz` | RViz configuration for visualization |
| `launch/view_robot.launch.py` | Launches robot_state_publisher, joint_state_publisher_gui, RViz |
| `test/test_description.py` | Tests for URDF existence and validity |

**Key Features**:
- Modular Xacro macros for reusability
- Proper mass and inertia calculations
- Color-coded materials for visual clarity
- End effector frame for manipulation

### Package: med_robot_gazebo

**Purpose**: Gazebo Ignition simulation environment

| File | Content |
|------|---------|
| `worlds/med_delivery.sdf` | Complete world with:<br>- Ground plane<br>- Work table<br>- Medicine shelf<br>- Medicine box (movable)<br>- Green delivery platform<br>- Lighting |
| `models/med_robot_gazebo.urdf.xacro` | Gazebo-specific robot model with:<br>- Gazebo materials<br>- Camera sensor<br>- ros2_control integration<br>- Physics properties |
| `config/robot_controllers.yaml` | Controller configuration:<br>- Joint trajectory controller<br>- Gripper controller<br>- Joint state broadcaster |
| `launch/sim.launch.py` | Launches Gazebo + robot + controllers |

**Key Features**:
- SDF format for modern Gazebo
- Camera sensor on end effector
- Realistic friction parameters
- ros2_control for standardized control

### Package: med_robot_control

**Purpose**: Motion control and task execution

| File | Content |
|------|---------|
| `pick_place_controller.py` | State machine with 9 states:<br>1. IDLE<br>2. MOVE_TO_PICKUP<br>3. LOWER_TO_BOX<br>4. CLOSE_GRIPPER<br>5. LIFT_BOX<br>6. MOVE_TO_DELIVERY<br>7. LOWER_TO_PLATFORM<br>8. OPEN_GRIPPER<br>9. RETURN_HOME |
| `trajectory_executor.py` | Multi-waypoint trajectory execution |
| `gripper_controller.py` | Simple gripper position interface |
| `test/test_control.py` | Import and functionality tests |

**Key Features**:
- Action client interface for trajectories
- Predefined waypoint library
- Command-based state transitions
- Error handling and recovery

### Package: med_robot_ai

**Purpose**: AI/ML perception and decision-making

| File | Content |
|------|---------|
| `perception_node.py` | Placeholder for:<br>- Camera image processing<br>- Object detection<br>- LiDAR processing<br>- Scene understanding |
| `target_pose_estimator.py` | Estimates optimal poses for:<br>- Pickup operations<br>- Delivery placement<br>- IK-aware positioning |
| `rl_agent.py` | Placeholder for:<br>- RL policy loading<br>- State encoding<br>- Action inference<br>- Online learning |
| `test/test_ai.py` | Module import tests |

**Key Features**:
- Extensible perception pipeline
- ROS 2 topic-based architecture
- Ready for ML model integration
- Placeholder implementations with TODOs

### Package: ai_robot_assistant

**Purpose**: Groq AI-powered natural language control

| File | Content |
|------|---------|
| `chat_orchestrator.py` | - Groq API client<br>- Natural language processing<br>- Context management<br>- Response parsing<br>- Demo mode fallback |
| `ai_planner.py` | - Action mapping<br>- Command generation<br>- Status reporting<br>- Parameter extraction |
| `autonomous_sequence.py` | - Automated demo workflow<br>- AI query generation<br>- Status monitoring |
| `.env.example` | Environment variable template |
| `test/test_assistant.py` | Module and API tests |

**Key Features**:
- Groq LLM integration
- Conversation history
- JSON plan extraction
- Robust error handling
- Works offline in demo mode

## Key Configuration Points

### Robot Dimensions
**File**: `src/med_robot_description/urdf/med_robot.urdf.xacro`
```xml
<xacro:property name="link1_length" value="0.3"/>
<xacro:property name="link2_length" value="0.25"/>
<xacro:property name="link3_length" value="0.2"/>
```

### Joint Limits
**File**: `src/med_robot_description/urdf/med_robot.urdf.xacro`
```xml
<limit lower="${-pi}" upper="${pi}" effort="50.0" velocity="2.0"/>
```

### Pick-Place Waypoints
**File**: `src/med_robot_control/med_robot_control/pick_place_controller.py`
```python
self.poses = {
    'home': [0.0, 0.0, 0.0, 0.0],
    'pickup_approach': [1.2, -0.5, 0.3, 0.0],
    'pickup_grasp': [1.2, -0.7, 0.5, 0.0],
    'delivery_approach': [-0.8, -0.3, 0.2, 0.0],
    'delivery_place': [-0.8, -0.5, 0.4, 0.0],
}
```

### Object Positions (Gazebo)
**File**: `src/med_robot_gazebo/worlds/med_delivery.sdf`
```xml
<!-- Medicine box location -->
<pose>0.5 0.3 0.585 0 0 0</pose>

<!-- Delivery platform location -->
<pose>-0.3 -0.2 0.525 0 0 0</pose>
```

### AI System Prompt
**File**: `src/ai_robot_assistant/ai_robot_assistant/chat_orchestrator.py`
```python
def build_system_prompt(self):
    return f"""You are an AI assistant for a medical delivery robotic arm..."""
```

### Controller Gains
**File**: `src/med_robot_gazebo/config/robot_controllers.yaml`
```yaml
controller_manager:
  ros__parameters:
    update_rate: 100  # Hz
```

## Data Flow

### Control Flow
```
User/AI → /robot_command → PickPlaceController → State Machine
    ↓
ArmController (Action Client) → JointTrajectoryController → Robot
    ↓
GripperController (Action Client) → GripperActionController → Gripper
```

### AI Flow
```
User → /user_query → ChatOrchestrator → Groq API
    ↓
/ai_response (to user)
    ↓
/ai_command (JSON plan) → AIPlanner
    ↓
/robot_command → PickPlaceController
```

### Perception Flow
```
Camera → /robot/camera/image_raw → PerceptionNode
    ↓
/detected_objects → TargetPoseEstimator
    ↓
/target_pickup_pose → Control System
```

## Build Order

When running `colcon build`, packages build in dependency order:

1. **med_robot_description** (no dependencies)
2. **med_robot_gazebo** (depends on description)
3. **med_robot_control** (pure Python, minimal deps)
4. **med_robot_ai** (pure Python, minimal deps)
5. **ai_robot_assistant** (pure Python, minimal deps)

## Testing Structure

Each package includes:
- **Unit Tests**: Basic import and functionality checks
- **Integration Tests**: TODO markers for full system tests
- **Test Discovery**: pytest automatically finds `test_*.py` files

Run tests:
```bash
colcon test                                    # All packages
colcon test --packages-select med_robot_control  # Specific package
colcon test-result --verbose                   # View results
```

## Extension Points

### Add New Package
1. Create in `src/your_package/`
2. Add `package.xml` and `setup.py`/`CMakeLists.txt`
3. Build: `colcon build --packages-select your_package`

### Add New Node
1. Create Python file in `package/package/your_node.py`
2. Add entry point in `setup.py`
3. Rebuild and run: `ros2 run package your_node`

### Add New Launch File
1. Create in `package/launch/your_launch.py`
2. Update `setup.py` data_files
3. Rebuild and launch: `ros2 launch package your_launch.py`

## Common Modifications

### Change Robot Appearance
Edit `med_robot.urdf.xacro` → Update materials and geometries

### Adjust Control Behavior
Edit `pick_place_controller.py` → Modify state machine logic

### Customize AI Responses
Edit `chat_orchestrator.py` → Update system prompt

### Add Objects to World
Edit `med_delivery.sdf` → Add new `<model>` elements

---

**This structure follows ROS 2 best practices for modularity, reusability, and maintainability.**
