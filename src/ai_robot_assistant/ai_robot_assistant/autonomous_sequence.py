#!/usr/bin/env python3
"""
Autonomous Sequence Node
Demonstrates automated AI workflow by requesting tasks via chat service
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import time


class AutonomousSequence(Node):
    """
    Autonomous sequence demonstration that uses the AI chat service
    to request and execute pick-and-place operations.
    
    Publishes to:
        - /user_query: Sends natural language requests to AI assistant
    
    Subscribes to:
        - /ai_response: Receives AI responses
        - /planning_status: Monitors execution status
    """
    
    def __init__(self):
        super().__init__('autonomous_sequence')
        
        # Publishers
        self.query_pub = self.create_publisher(String, '/user_query', 10)
        
        # Subscribers
        self.response_sub = self.create_subscription(
            String,
            '/ai_response',
            self.response_callback,
            10
        )
        
        self.status_sub = self.create_subscription(
            String,
            '/planning_status',
            self.status_callback,
            10
        )
        
        # State
        self.last_response = None
        self.last_status = None
        self.sequence_active = False
        
        # Timer for autonomous behavior
        self.timer = self.create_timer(5.0, self.autonomous_loop)
        
        self.get_logger().info('Autonomous Sequence Node initialized')
    
    def response_callback(self, msg):
        """Handle AI responses"""
        self.last_response = msg.data
        self.get_logger().info(f'AI says: {msg.data}')
    
    def status_callback(self, msg):
        """Handle planning status updates"""
        self.last_status = msg.data
        self.get_logger().info(f'Planning status: {msg.data}')
    
    def autonomous_loop(self):
        """
        Main autonomous behavior loop.
        Requests pick-and-place operation from AI assistant.
        """
        if not self.sequence_active:
            self.get_logger().info('Requesting pick-and-place from AI assistant...')
            
            query = String()
            query.data = "Please pick up the medicine box and place it on the green delivery platform"
            self.query_pub.publish(query)
            
            self.sequence_active = True
    
    def request_task(self, task_description):
        """
        Request a task from the AI assistant
        
        Args:
            task_description: Natural language task description
        """
        query = String()
        query.data = task_description
        self.query_pub.publish(query)
        self.get_logger().info(f'Requested: {task_description}')


def main(args=None):
    rclpy.init(args=args)
    node = AutonomousSequence()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
