# System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         MEDICAL DELIVERY SIMULATION                          │
│                              (med_delivery_sim)                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Natural Language: "Pick medicine and deliver to green platform"            │
│         │                                                                    │
│         └──────► /user_query (String)                                       │
│                                                                              │
│  Manual Command: "start", "reset", "stop"                                   │
│         │                                                                    │
│         └──────► /robot_command (String)                                    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI ASSISTANT LAYER                                   │
│                      (ai_robot_assistant package)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────────┐         ┌──────────────────────┐                 │
│  │ Chat Orchestrator    │────────►│ Groq API (Cloud)     │                 │
│  │                      │         │ - llama-3.3-70b      │                 │
│  │ - Context building   │◄────────│ - Natural language   │                 │
│  │ - Query processing   │         │   understanding      │                 │
│  │ - Response parsing   │         └──────────────────────┘                 │
│  │ - Plan extraction    │                                                   │
│  └───────┬──────────────┘                                                   │
│          │                                                                   │
│          ├──────► /ai_response (String) ──────► User Feedback               │
│          │                                                                   │
│          └──────► /ai_command (JSON)                                        │
│                         │                                                    │
│                         ▼                                                    │
│  ┌──────────────────────────────────────┐                                   │
│  │ AI Planner                           │                                   │
│  │                                      │                                   │
│  │ - Action mapping                     │                                   │
│  │ - pick_and_place → "start"          │                                   │
│  │ - move_home → "reset"               │                                   │
│  │ - Parameter extraction              │                                   │
│  └────────┬─────────────────────────────┘                                   │
│           │                                                                  │
│           └──────► /robot_command (String)                                  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          AI PERCEPTION LAYER                                 │
│                        (med_robot_ai package)                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────┐      ┌──────────────────┐      ┌─────────────────┐    │
│  │ Perception     │      │ Target Pose      │      │ RL Agent        │    │
│  │ Node           │      │ Estimator        │      │                 │    │
│  │                │      │                  │      │ - Policy        │    │
│  │ - Camera proc  │─────►│ - Pickup pose    │      │ - State encode  │    │
│  │ - Object det   │      │ - Delivery pose  │      │ - Action decode │    │
│  │ - LiDAR proc   │      │ - IK awareness   │      │                 │    │
│  └────────────────┘      └──────────────────┘      └─────────────────┘    │
│         │                         │                         │               │
│         ▼                         ▼                         ▼               │
│  /detected_objects        /target_pickup_pose      /rl_action              │
│                          /target_delivery_pose                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          CONTROL LAYER                                       │
│                      (med_robot_control package)                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────┐     │
│  │ Pick-Place Controller (State Machine)                              │     │
│  │                                                                     │     │
│  │  [IDLE] → [MOVE_TO_PICKUP] → [LOWER_TO_BOX] → [CLOSE_GRIPPER]    │     │
│  │     ↑                                                        │      │     │
│  │     └────────────────[RETURN_HOME]◄──────────────────────────┘     │     │
│  │                           ▲                                         │     │
│  │     ┌─────────────────────┘                                        │     │
│  │     │                                                               │     │
│  │  [LIFT_BOX] → [MOVE_TO_DELIVERY] → [LOWER] → [OPEN_GRIPPER]      │     │
│  │                                                                     │     │
│  └──────────┬──────────────────────────────────────────┬─────────────┘     │
│             │                                           │                   │
│             ▼                                           ▼                   │
│  ┌─────────────────────┐                    ┌──────────────────┐           │
│  │ Trajectory Executor │                    │ Gripper Control  │           │
│  │                     │                    │                  │           │
│  │ - Multi-waypoint    │                    │ - Open/Close     │           │
│  │ - Smooth motion     │                    │ - Position ctrl  │           │
│  │ - Action client     │                    │ - Force control  │           │
│  └──────────┬──────────┘                    └────────┬─────────┘           │
│             │                                        │                     │
│             └────────────────┬───────────────────────┘                     │
│                              │                                             │
└──────────────────────────────┼─────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ROS2_CONTROL INTERFACE                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────────┐         ┌─────────────────────┐                    │
│  │ Joint Trajectory   │         │ Gripper Action      │                    │
│  │ Controller         │         │ Controller          │                    │
│  │                    │         │                     │                    │
│  │ - Position control │         │ - Position control  │                    │
│  │ - joint1-4         │         │ - left/right finger │                    │
│  └─────────┬──────────┘         └──────────┬──────────┘                    │
│            │                               │                                │
│            └───────────────┬───────────────┘                                │
│                            │                                                │
│            ┌───────────────┴──────────────┐                                 │
│            │ Joint State Broadcaster      │                                 │
│            │                              │                                 │
│            │ - Publishes /joint_states    │                                 │
│            └───────────────┬──────────────┘                                 │
│                            │                                                │
└────────────────────────────┼────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          SIMULATION LAYER                                    │
│                      (med_robot_gazebo package)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │ Gazebo Ignition World                                             │      │
│  │                                                                   │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │      │
│  │  │ Work Table   │  │ Medicine     │  │ Delivery     │           │      │
│  │  │              │  │ Shelf        │  │ Platform     │           │      │
│  │  │ - 4 legs     │  │ - 3 walls    │  │ - Green      │           │      │
│  │  │ - Wood top   │  │ - White      │  │ - Static     │           │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘           │      │
│  │                                                                   │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │      │
│  │  │ Medicine Box │  │ Lighting     │  │ Physics      │           │      │
│  │  │              │  │              │  │              │           │      │
│  │  │ - Red        │  │ - Directional│  │ - Gravity    │           │      │
│  │  │ - Movable    │  │ - Point light│  │ - Collision  │           │      │
│  │  │ - Graspable  │  │              │  │ - Friction   │           │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘           │      │
│  │                                                                   │      │
│  └───────────────────────────────────────────────────────────────────      │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │ Robot Model (4-DOF + Gripper)                                     │      │
│  │                                                                   │      │
│  │     world                                                         │      │
│  │       │                                                           │      │
│  │       └──► base_link ──► link1 ──► link2 ──► link3              │      │
│  │                (base rot)  (shoulder)(elbow)                     │      │
│  │                              │                                    │      │
│  │                              └──► gripper_base ──► end_effector  │      │
│  │                                      │         (with camera)     │      │
│  │                                      ├──► left_finger            │      │
│  │                                      └──► right_finger           │      │
│  │                                                                   │      │
│  └───────────────────────────────────────────────────────────────────      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        VISUALIZATION LAYER                                   │
│                    (med_robot_description package)                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────────┐         ┌──────────────────────┐                 │
│  │ Robot State          │────────►│ RViz2                │                 │
│  │ Publisher            │         │                      │                 │
│  │                      │         │ - Robot model        │                 │
│  │ - URDF processing    │         │ - TF frames          │                 │
│  │ - TF broadcasting    │         │ - Grid               │                 │
│  └──────────────────────┘         │ - Camera view        │                 │
│                                    └──────────────────────┘                 │
│  ┌──────────────────────┐                                                   │
│  │ Joint State          │                                                   │
│  │ Publisher GUI        │                                                   │
│  │                      │                                                   │
│  │ - Interactive sliders│                                                   │
│  │ - Manual control     │                                                   │
│  └──────────────────────┘                                                   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘


══════════════════════════════════════════════════════════════════════════════
                               DATA FLOW
══════════════════════════════════════════════════════════════════════════════

User Input:
  Natural Language ──────────────────────────► AI Processing
       │                                            │
       │                                            ▼
       │                                      Action Planning
       │                                            │
       └──► Manual Command ──┐                     │
                              │                     │
                              ▼                     ▼
                         State Machine ◄────────────┘
                              │
                              ├──► Trajectory Execution
                              │
                              └──► Gripper Control
                                    │
                                    ▼
                            ROS2 Controllers
                                    │
                                    ▼
                            Gazebo Simulation
                                    │
                                    ├──► Physics Engine
                                    │
                                    └──► Rendering
                                          │
                                          ▼
                                    Visualization


══════════════════════════════════════════════════════════════════════════════
                             TOPIC GRAPH
══════════════════════════════════════════════════════════════════════════════

/user_query ───────────────► chat_orchestrator ────┬──► /ai_response
                                    │               │
                                    └──► Groq API   │
                                           │        │
                                           ▼        │
                                    /ai_command ────┴──► ai_planner
                                                              │
                                                              ▼
/robot_command ◄──────────────────────────────────────────────┘
       │
       └──► pick_place_controller ──┬──► /arm_controller/follow_joint_trajectory
                                     │
                                     └──► /gripper_controller/gripper_cmd

/robot/camera/image_raw ──► perception_node ──► /detected_objects
                                    │
                                    └──► target_pose_estimator
                                              │
                                              ├──► /target_pickup_pose
                                              └──► /target_delivery_pose

/joint_states ◄──── joint_state_broadcaster ◄──── Gazebo


══════════════════════════════════════════════════════════════════════════════
                          COMPONENT INTERACTIONS
══════════════════════════════════════════════════════════════════════════════

┌─────────────┐    Query     ┌─────────────┐    Plan    ┌─────────────┐
│   Human     │─────────────►│  Groq AI    │───────────►│ AI Planner  │
│             │              │             │            │             │
│ - Voice     │   Response   │ - LLM       │            │ - Action    │
│ - Text      │◄─────────────│ - Context   │            │   mapping   │
└─────────────┘              └─────────────┘            └──────┬──────┘
                                                                │
                                                                │ Command
                                                                ▼
┌─────────────┐   Camera    ┌─────────────┐   Poses   ┌─────────────┐
│   Robot     │────────────►│ Perception  │──────────►│   Control   │
│             │             │             │           │             │
│ - Sensors   │   State     │ - Vision    │           │ - State     │
│ - Actuators │◄────────────│ - Lidar     │           │   machine   │
└─────────────┘             └─────────────┘           │ - Trajectory│
      ▲                                                └──────┬──────┘
      │                                                       │
      │                        Motion Commands                │
      └───────────────────────────────────────────────────────┘


══════════════════════════════════════════════════════════════════════════════

Legend:
  ──► : Data flow
  ◄── : Feedback
  ─┬─ : Branching
  └─► : Connection
  ▼   : Flow direction

```
