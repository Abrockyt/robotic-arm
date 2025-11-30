#!/usr/bin/env python3
"""
Pick and Place Controller Node
Implements a state machine for picking medicine box and placing it on delivery platform
"""
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from enum import Enum
import math


class RobotState(Enum):
    """State machine states for pick and place operation"""
    IDLE = 0
    MOVE_TO_PICKUP = 1
    LOWER_TO_BOX = 2
    CLOSE_GRIPPER = 3
    LIFT_BOX = 4
    MOVE_TO_DELIVERY = 5
    LOWER_TO_PLATFORM = 6
    OPEN_GRIPPER = 7
    RETURN_HOME = 8
    COMPLETE = 9


class PickPlaceController(Node):
    """
    State machine controller for pick-and-place operations.
    
    Subscribes to:
        - /joint_states: Current robot joint positions
        - /robot_command: External commands to trigger pick-place sequence
    
    Action Clients:
        - /arm_controller/follow_joint_trajectory: Arm motion control
        - /gripper_controller/gripper_cmd: Gripper control
    """
    
    def __init__(self):
        super().__init__('pick_place_controller')
        
        # State machine
        self.current_state = RobotState.IDLE
        self.target_pose = None
        
        # Joint state subscriber
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )
        
        # Command subscriber
        self.command_sub = self.create_subscription(
            String,
            '/robot_command',
            self.command_callback,
            10
        )
        
        # Action clients
        self.arm_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )
        
        self.gripper_client = ActionClient(
            self,
            GripperCommand,
            '/gripper_controller/gripper_cmd'
        )
        
        # Current joint positions
        self.current_joints = None
        
        # Predefined poses (customize these based on your setup)
        self.poses = {
            'home': [0.0, 0.0, 0.0, 0.0],  # joint1, joint2, joint3, joint4
            'pickup_approach': [1.2, -0.5, 0.3, 0.0],
            'pickup_grasp': [1.2, -0.7, 0.5, 0.0],
            'delivery_approach': [-0.8, -0.3, 0.2, 0.0],
            'delivery_place': [-0.8, -0.5, 0.4, 0.0],
        }
        
        self.gripper_open = 0.04
        self.gripper_closed = 0.0
        
        self.get_logger().info('Pick-Place Controller initialized')
        
        # Timer for state machine execution
        self.timer = self.create_timer(0.1, self.state_machine_update)
    
    def joint_state_callback(self, msg):
        """Update current joint positions"""
        # Extract arm joints (joint1-4)
        try:
            self.current_joints = {
                name: position 
                for name, position in zip(msg.name, msg.position)
            }
        except Exception as e:
            self.get_logger().warn(f'Error processing joint states: {e}')
    
    def command_callback(self, msg):
        """Handle external commands"""
        command = msg.data.lower()
        
        if command == 'start' and self.current_state == RobotState.IDLE:
            self.get_logger().info('Starting pick-and-place sequence')
            self.current_state = RobotState.MOVE_TO_PICKUP
        elif command == 'reset':
            self.get_logger().info('Resetting to home position')
            self.current_state = RobotState.RETURN_HOME
        elif command == 'stop':
            self.get_logger().info('Stopping sequence')
            self.current_state = RobotState.IDLE
    
    def state_machine_update(self):
        """Main state machine loop"""
        if self.current_state == RobotState.IDLE:
            pass
        
        elif self.current_state == RobotState.MOVE_TO_PICKUP:
            self.get_logger().info('State: Moving to pickup position')
            self.move_arm(self.poses['pickup_approach'])
            self.current_state = RobotState.LOWER_TO_BOX
        
        elif self.current_state == RobotState.LOWER_TO_BOX:
            self.get_logger().info('State: Lowering to box')
            self.move_arm(self.poses['pickup_grasp'])
            self.current_state = RobotState.CLOSE_GRIPPER
        
        elif self.current_state == RobotState.CLOSE_GRIPPER:
            self.get_logger().info('State: Closing gripper')
            self.control_gripper(self.gripper_closed)
            self.current_state = RobotState.LIFT_BOX
        
        elif self.current_state == RobotState.LIFT_BOX:
            self.get_logger().info('State: Lifting box')
            self.move_arm(self.poses['pickup_approach'])
            self.current_state = RobotState.MOVE_TO_DELIVERY
        
        elif self.current_state == RobotState.MOVE_TO_DELIVERY:
            self.get_logger().info('State: Moving to delivery position')
            self.move_arm(self.poses['delivery_approach'])
            self.current_state = RobotState.LOWER_TO_PLATFORM
        
        elif self.current_state == RobotState.LOWER_TO_PLATFORM:
            self.get_logger().info('State: Lowering to platform')
            self.move_arm(self.poses['delivery_place'])
            self.current_state = RobotState.OPEN_GRIPPER
        
        elif self.current_state == RobotState.OPEN_GRIPPER:
            self.get_logger().info('State: Opening gripper')
            self.control_gripper(self.gripper_open)
            self.current_state = RobotState.RETURN_HOME
        
        elif self.current_state == RobotState.RETURN_HOME:
            self.get_logger().info('State: Returning home')
            self.move_arm(self.poses['home'])
            self.current_state = RobotState.COMPLETE
        
        elif self.current_state == RobotState.COMPLETE:
            self.get_logger().info('Pick-and-place sequence complete!')
            self.current_state = RobotState.IDLE
    
    def move_arm(self, target_positions):
        """
        Send trajectory goal to arm controller
        
        Args:
            target_positions: List of 4 joint positions [j1, j2, j3, j4]
        """
        if not self.arm_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().warn('Arm controller not available')
            return
        
        # Create trajectory message
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory = JointTrajectory()
        goal_msg.trajectory.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']
        
        point = JointTrajectoryPoint()
        point.positions = target_positions
        point.time_from_start.sec = 2  # 2 second movement duration
        
        goal_msg.trajectory.points = [point]
        
        # Send goal asynchronously
        self.arm_client.send_goal_async(goal_msg)
        self.get_logger().info(f'Moving arm to: {target_positions}')
    
    def control_gripper(self, position):
        """
        Send gripper command
        
        Args:
            position: Target gripper position (0.0 = closed, 0.04 = open)
        """
        if not self.gripper_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().warn('Gripper controller not available')
            return
        
        goal_msg = GripperCommand.Goal()
        goal_msg.command.position = position
        goal_msg.command.max_effort = 10.0
        
        self.gripper_client.send_goal_async(goal_msg)
        self.get_logger().info(f'Setting gripper to: {position}')


def main(args=None):
    rclpy.init(args=args)
    node = PickPlaceController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
