#!/usr/bin/env python3
"""
Gripper Controller Node
Provides simple gripper control interface
"""
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import GripperCommand
from std_msgs.msg import Float64


class GripperController(Node):
    """
    Simple gripper control interface.
    
    Subscribes to:
        - /gripper_command: Float64 messages for gripper position
    
    Action Client:
        - /gripper_controller/gripper_cmd: Gripper action interface
    """
    
    def __init__(self):
        super().__init__('gripper_controller')
        
        self.gripper_client = ActionClient(
            self,
            GripperCommand,
            '/gripper_controller/gripper_cmd'
        )
        
        self.command_sub = self.create_subscription(
            Float64,
            '/gripper_command',
            self.command_callback,
            10
        )
        
        self.get_logger().info('Gripper Controller initialized')
    
    def command_callback(self, msg):
        """Handle gripper position commands"""
        position = msg.data
        self.set_gripper(position)
    
    def set_gripper(self, position, max_effort=10.0):
        """
        Set gripper position
        
        Args:
            position: Target position (0.0 = closed, 0.04 = fully open)
            max_effort: Maximum effort in Newtons
        """
        if not self.gripper_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().warn('Gripper controller not available')
            return
        
        goal_msg = GripperCommand.Goal()
        goal_msg.command.position = max(0.0, min(0.04, position))
        goal_msg.command.max_effort = max_effort
        
        self.gripper_client.send_goal_async(goal_msg)
        self.get_logger().info(f'Gripper position set to: {goal_msg.command.position}')
    
    def open_gripper(self):
        """Fully open the gripper"""
        self.set_gripper(0.04)
    
    def close_gripper(self):
        """Fully close the gripper"""
        self.set_gripper(0.0)


def main(args=None):
    rclpy.init(args=args)
    node = GripperController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
