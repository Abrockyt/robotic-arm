#!/usr/bin/env python3
"""
Chat Orchestrator Node
Main interface for AI-powered robot assistance using Groq API
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import os
import json
from pathlib import Path


class ChatOrchestrator(Node):
    """
    AI Chat Orchestrator using Groq API for natural language robot control.
    
    Subscribes to:
        - /user_query: Natural language queries from users
        - /robot_status: Current robot state and task information
    
    Publishes:
        - /ai_response: Natural language responses from AI
        - /ai_command: Actionable commands generated from AI responses
    
    Uses Groq API to:
        - Interpret user requests in natural language
        - Generate contextual guidance based on robot state
        - Convert high-level intentions to robot actions
    """
    
    def __init__(self):
        super().__init__('chat_orchestrator')
        
        # Load environment variables
        self.load_environment()
        
        # Initialize Groq client
        self.groq_client = None
        self.initialize_groq()
        
        # Subscribers
        self.query_sub = self.create_subscription(
            String,
            '/user_query',
            self.query_callback,
            10
        )
        
        self.status_sub = self.create_subscription(
            String,
            '/robot_status',
            self.status_callback,
            10
        )
        
        # Publishers
        self.response_pub = self.create_publisher(String, '/ai_response', 10)
        self.command_pub = self.create_publisher(String, '/ai_command', 10)
        
        # State
        self.robot_status = "idle"
        self.current_task = "none"
        self.conversation_history = []
        
        self.get_logger().info('Chat Orchestrator initialized')
    
    def load_environment(self):
        """Load environment variables from .env file"""
        env_file = Path(__file__).parent.parent / '.env'
        
        if env_file.exists():
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        
        self.api_key = os.getenv('GROQ_API_KEY', '')
        self.model = os.getenv('GROQ_MODEL', 'llama-3.3-70b-versatile')
        self.temperature = float(os.getenv('GROQ_TEMPERATURE', '0.7'))
        
        if not self.api_key or self.api_key == 'your_groq_api_key_here':
            self.get_logger().warn(
                'GROQ_API_KEY not set! Please configure .env file. '
                'Running in demo mode with mock responses.'
            )
    
    def initialize_groq(self):
        """Initialize Groq API client"""
        try:
            # Only import if API key is available
            if self.api_key and self.api_key != 'your_groq_api_key_here':
                from groq import Groq
                self.groq_client = Groq(api_key=self.api_key)
                self.get_logger().info('Groq client initialized successfully')
            else:
                self.get_logger().warn('Running without Groq API - using mock responses')
        except ImportError:
            self.get_logger().error(
                'Groq package not installed. Install with: pip install groq'
            )
        except Exception as e:
            self.get_logger().error(f'Failed to initialize Groq client: {e}')
    
    def status_callback(self, msg):
        """Update robot status information"""
        try:
            status_data = json.loads(msg.data)
            self.robot_status = status_data.get('status', 'unknown')
            self.current_task = status_data.get('task', 'none')
        except json.JSONDecodeError:
            self.robot_status = msg.data
    
    def query_callback(self, msg):
        """Handle user queries"""
        user_query = msg.data
        self.get_logger().info(f'Received query: {user_query}')
        
        # Generate AI response
        ai_response, ai_plan = self.process_query(user_query)
        
        # Publish response
        response_msg = String()
        response_msg.data = ai_response
        self.response_pub.publish(response_msg)
        
        # Publish command if plan exists
        if ai_plan:
            command_msg = String()
            command_msg.data = json.dumps(ai_plan)
            self.command_pub.publish(command_msg)
        
        self.get_logger().info(f'AI Response: {ai_response}')
    
    def process_query(self, query):
        """
        Process user query using Groq API
        
        Args:
            query: User's natural language query
        
        Returns:
            tuple: (ai_response_text, action_plan_dict)
        """
        # Build context message
        system_prompt = self.build_system_prompt()
        
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": query
        })
        
        if self.groq_client:
            try:
                # Call Groq API
                response = self.call_groq_api(system_prompt, query)
                
                # Parse response to extract text and plan
                ai_text, plan = self.parse_ai_response(response)
                
                # Add assistant response to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                return ai_text, plan
            
            except Exception as e:
                self.get_logger().error(f'Groq API error: {e}')
                return self.generate_mock_response(query)
        else:
            # Use mock response if Groq not available
            return self.generate_mock_response(query)
    
    def build_system_prompt(self):
        """Build system prompt with robot context"""
        return f"""You are an AI assistant for a medical delivery robotic arm.

Current Robot Status:
- State: {self.robot_status}
- Current Task: {self.current_task}

Robot Capabilities:
- 4-DOF robotic arm with gripper
- Can pick and place medicine boxes
- Has camera vision for object detection
- Operates in a workspace with a shelf and delivery platform

Available Actions:
- pick_medicine: Pick up medicine box from shelf
- place_delivery: Place medicine box on green delivery platform
- move_home: Return to home position
- open_gripper: Open the gripper
- close_gripper: Close the gripper

When a user asks you to perform an action, respond with:
1. A natural language explanation of what you'll do
2. A JSON action plan in this format:
{{
  "action": "action_name",
  "parameters": {{}},
  "steps": ["step1", "step2", ...]
}}

Be helpful, concise, and safety-conscious."""
    
    def call_groq_api(self, system_prompt, user_query):
        """
        Call Groq API with system prompt and user query
        
        Args:
            system_prompt: System context prompt
            user_query: User's query
        
        Returns:
            str: AI response text
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ]
        
        # Add conversation history (last 5 messages)
        if len(self.conversation_history) > 0:
            messages.extend(self.conversation_history[-5:])
        
        completion = self.groq_client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=1024,
        )
        
        return completion.choices[0].message.content
    
    def parse_ai_response(self, response):
        """
        Parse AI response to extract natural language and action plan
        
        Args:
            response: Raw AI response text
        
        Returns:
            tuple: (response_text, action_plan_dict or None)
        """
        # Try to extract JSON plan from response
        import re
        
        json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if not json_match:
            json_match = re.search(r'\{[^{}]*"action"[^{}]*\}', response, re.DOTALL)
        
        if json_match:
            try:
                plan = json.loads(json_match.group(1) if json_match.lastindex else json_match.group(0))
                text = response.replace(json_match.group(0), '').strip()
                return text, plan
            except json.JSONDecodeError:
                pass
        
        return response, None
    
    def generate_mock_response(self, query):
        """
        Generate mock response when Groq API is not available
        
        Args:
            query: User query
        
        Returns:
            tuple: (mock_response, mock_plan)
        """
        query_lower = query.lower()
        
        if 'pick' in query_lower and 'medicine' in query_lower:
            return (
                "I'll help you pick the medicine box from the shelf and place it on the delivery platform.",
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
            )
        elif 'home' in query_lower:
            return (
                "Moving the robot back to home position.",
                {
                    "action": "move_home",
                    "parameters": {},
                    "steps": ["Return to home position"]
                }
            )
        else:
            return (
                f"I understand you want to: {query}. However, I'm running in demo mode. "
                "Please configure GROQ_API_KEY for full AI capabilities.",
                None
            )


def main(args=None):
    rclpy.init(args=args)
    node = ChatOrchestrator()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
