#!/usr/bin/env python3
"""
AI Planner Node
Converts high-level AI commands into executable robot actions
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json


class AIPlanner(Node):
    """
    AI Planner that converts AI-generated plans into ROS 2 commands.
    
    Subscribes to:
        - /ai_command: JSON action plans from chat orchestrator
    
    Publishes:
        - /robot_command: Concrete robot commands
        - /planning_status: Status of plan execution
    
    Converts high-level actions (e.g., "pick_medicine") into
    specific robot commands (e.g., "start" on /robot_command)
    """
    
    def __init__(self):
        super().__init__('ai_planner')
        
        # Subscribers
        self.command_sub = self.create_subscription(
            String,
            '/ai_command',
            self.command_callback,
            10
        )
        
        # Publishers
        self.robot_cmd_pub = self.create_publisher(String, '/robot_command', 10)
        self.status_pub = self.create_publisher(String, '/planning_status', 10)
        
        # Action mapping
        self.action_map = {
            'pick_and_place': self.execute_pick_and_place,
            'pick_medicine': self.execute_pick_and_place,
            'move_home': self.execute_move_home,
            'open_gripper': self.execute_open_gripper,
            'close_gripper': self.execute_close_gripper,
        }
        
        self.get_logger().info('AI Planner initialized')
    
    def command_callback(self, msg):
        """Handle AI commands"""
        try:
            plan = json.loads(msg.data)
            action = plan.get('action', '')
            parameters = plan.get('parameters', {})
            
            self.get_logger().info(f'Received plan: {action}')
            
            # Execute action
            if action in self.action_map:
                self.action_map[action](parameters)
                self.publish_status(f'Executing: {action}')
            else:
                self.get_logger().warn(f'Unknown action: {action}')
                self.publish_status(f'Unknown action: {action}')
        
        except json.JSONDecodeError as e:
            self.get_logger().error(f'Failed to parse command: {e}')
    
    def execute_pick_and_place(self, parameters):
        """Execute pick and place sequence"""
        self.get_logger().info('Executing pick-and-place sequence')
        
        # Send start command to pick_place_controller
        cmd = String()
        cmd.data = 'start'
        self.robot_cmd_pub.publish(cmd)
    
    def execute_move_home(self, parameters):
        """Move robot to home position"""
        self.get_logger().info('Moving to home position')
        
        cmd = String()
        cmd.data = 'reset'
        self.robot_cmd_pub.publish(cmd)
    
    def execute_open_gripper(self, parameters):
        """Open the gripper"""
        self.get_logger().info('Opening gripper')
        
        # In a full implementation, this would publish to gripper_command topic
        # For now, we'll just log it
        self.publish_status('Gripper opened')
    
    def execute_close_gripper(self, parameters):
        """Close the gripper"""
        self.get_logger().info('Closing gripper')
        
        # In a full implementation, this would publish to gripper_command topic
        self.publish_status('Gripper closed')
    
    def publish_status(self, status):
        """Publish planning status"""
        msg = String()
        msg.data = status
        self.status_pub.publish(msg)
        self.get_logger().info(f'Status: {status}')


def main(args=None):
    rclpy.init(args=args)
    node = AIPlanner()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
