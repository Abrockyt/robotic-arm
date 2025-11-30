# AI Chatbot Integration Guide

## Overview

The `ai_robot_assistant` package provides natural language control of the robotic arm using Groq's LLM API. This enables users to command the robot using conversational language instead of low-level commands.

## Architecture

```
User Query → Chat Orchestrator → Groq API → AI Response
                                            ↓
                                      Action Plan
                                            ↓
                                      AI Planner
                                            ↓
                                   Robot Commands → Pick-Place Controller
```

## Components

### 1. Chat Orchestrator (`chat_orchestrator.py`)

**Purpose**: Main interface between users and the Groq API

**Key Features**:
- Natural language understanding via Groq
- Context-aware responses based on robot state
- JSON action plan extraction
- Conversation history management
- Fallback to demo mode without API key

**Topics**:
- **Subscribes**: `/user_query`, `/robot_status`
- **Publishes**: `/ai_response`, `/ai_command`

**Configuration**:
Environment variables in `.env`:
```bash
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_TEMPERATURE=0.7
```

### 2. AI Planner (`ai_planner.py`)

**Purpose**: Converts high-level AI plans into executable robot commands

**Key Features**:
- Action mapping from AI intentions to ROS commands
- Parameter extraction and validation
- Status reporting

**Topics**:
- **Subscribes**: `/ai_command`
- **Publishes**: `/robot_command`, `/planning_status`

**Supported Actions**:
- `pick_and_place` / `pick_medicine`
- `move_home`
- `open_gripper`
- `close_gripper`

### 3. Autonomous Sequence (`autonomous_sequence.py`)

**Purpose**: Demonstrates fully automated workflow

**Key Features**:
- Sends natural language requests to AI
- Monitors execution status
- Can be disabled for manual control

## Setting Up Groq API

### Step 1: Get API Key

1. Visit [https://console.groq.com](https://console.groq.com)
2. Create account or sign in
3. Navigate to **API Keys** section
4. Click **Create API Key**
5. Copy the generated key (save it securely)

### Step 2: Configure Environment

```bash
cd src/ai_robot_assistant
cp .env.example .env
```

Edit `.env`:
```bash
GROQ_API_KEY=gsk_your_actual_key_here
GROQ_MODEL=llama-3.3-70b-versatile  # or another model
GROQ_TEMPERATURE=0.7
```

### Step 3: Verify Installation

```bash
# Install Groq Python package
pip install groq

# Test (after building workspace)
ros2 run ai_robot_assistant chat_orchestrator
```

## Usage Examples

### Example 1: Basic Query

**User Command**:
```bash
ros2 topic pub /user_query std_msgs/msg/String \
  "data: 'Pick up the medicine box'" --once
```

**AI Response** (on `/ai_response`):
```
"I'll help you pick up the medicine box from the shelf. 
Starting the pick-and-place sequence now."
```

**Generated Plan** (on `/ai_command`):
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

### Example 2: Complex Query

**User Command**:
```bash
ros2 topic pub /user_query std_msgs/msg/String \
  "data: 'Can you deliver the medicine to the green platform and then return to standby?'" --once
```

**AI Processing**:
1. Understands multi-step request
2. Generates comprehensive action plan
3. Maps to `pick_and_place` action
4. Ensures return to home position

### Example 3: Status Query

**User Command**:
```bash
ros2 topic pub /user_query std_msgs/msg/String \
  "data: 'What is the robot doing?'" --once
```

**AI Response**:
```
"The robot is currently in idle state with no active task. 
It's ready to accept new commands."
```

## System Prompt Customization

The AI's behavior is defined by the system prompt in `chat_orchestrator.py`:

```python
def build_system_prompt(self):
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
```

**Customization Tips**:
- Add more robot capabilities
- Define additional actions
- Adjust personality (formal/casual)
- Add safety constraints
- Include domain-specific terminology

## Action Mapping Customization

In `ai_planner.py`, extend the action map:

```python
self.action_map = {
    'pick_and_place': self.execute_pick_and_place,
    'pick_medicine': self.execute_pick_and_place,
    'move_home': self.execute_move_home,
    'open_gripper': self.execute_open_gripper,
    'close_gripper': self.execute_close_gripper,
    
    # Add custom actions:
    'inspect_object': self.execute_inspect,
    'calibrate': self.execute_calibration,
    'emergency_stop': self.execute_estop,
}
```

Implement corresponding methods:

```python
def execute_inspect(self, parameters):
    """Custom inspection routine"""
    target_object = parameters.get('object', 'unknown')
    self.get_logger().info(f'Inspecting {target_object}')
    # Your implementation
```

## Demo Mode (Without API Key)

The system works without Groq API using mock responses:

**Features**:
- Recognizes common commands
- Returns predefined action plans
- Useful for testing and development

**Limitations**:
- No natural language understanding
- Limited to hardcoded responses
- No context awareness

**Enable Demo Mode**:
Simply don't configure `GROQ_API_KEY` or set it to `your_groq_api_key_here`

## Advanced Features

### Conversation History

The orchestrator maintains conversation context:

```python
self.conversation_history = []  # Last 5 messages retained
```

This enables:
- Multi-turn conversations
- Contextual follow-ups
- Reference to previous commands

### Robot Status Integration

AI responses adapt to current robot state:

```python
self.robot_status = "idle"  # or "moving", "gripping", etc.
self.current_task = "none"  # or "pick_medicine", etc.
```

**To update status** (from other nodes):
```bash
ros2 topic pub /robot_status std_msgs/msg/String \
  'data: "{\"status\": \"moving\", \"task\": \"pick_medicine\"}"' --once
```

### Response Parsing

The system extracts JSON plans from AI responses:

```python
def parse_ai_response(self, response):
    # Looks for JSON blocks in ```json ... ``` or inline
    # Extracts action plan
    # Returns (text, plan) tuple
```

**Supported formats**:
- Markdown code blocks: ` ```json {...} ``` `
- Inline JSON: Direct JSON object in response

## Monitoring and Debugging

### View AI Responses
```bash
ros2 topic echo /ai_response
```

### View Generated Commands
```bash
ros2 topic echo /ai_command
```

### View Planning Status
```bash
ros2 topic echo /planning_status
```

### Check Node Status
```bash
ros2 node info /chat_orchestrator
ros2 node info /ai_planner
```

### View Logs
```bash
# In real-time
ros2 topic echo /rosout | grep chat_orchestrator

# Or check node output directly in launch terminal
```

## Troubleshooting

### Issue: "Groq API key not set"

**Solution**:
1. Check `.env` file exists
2. Verify `GROQ_API_KEY` is set correctly
3. Restart the node after changing `.env`

### Issue: "Failed to initialize Groq client"

**Possible Causes**:
- `groq` package not installed: `pip install groq`
- Invalid API key
- Network connectivity issues

### Issue: "No response from AI"

**Check**:
1. Node is running: `ros2 node list | grep chat`
2. Topic published correctly
3. Check logs for errors

### Issue: "Actions not executing"

**Verify**:
1. AI planner is running
2. Pick-place controller is active
3. Check `/ai_command` topic is published
4. Verify action name is in `action_map`

## Performance Considerations

### Response Time
- Groq API: ~1-3 seconds per request
- Local processing: <100ms
- Total latency: 1-5 seconds typical

### Rate Limiting
- Groq free tier: Limited requests/minute
- Consider caching common responses
- Batch related queries

### Optimization Tips
1. **Reduce temperature** for deterministic responses
2. **Limit conversation history** to 5 messages
3. **Use shorter system prompts** for faster inference
4. **Cache common action plans** locally

## Security Best Practices

1. **Never commit `.env` files** with real API keys
2. **Use environment variables** in production
3. **Rotate API keys** periodically
4. **Limit API key permissions** on Groq dashboard
5. **Monitor API usage** for unexpected patterns

## Future Extensions

### Potential Enhancements

1. **Voice Integration**:
   - Add speech-to-text input
   - Text-to-speech for responses

2. **Vision-Language Models**:
   - Send camera images to multimodal LLMs
   - Visual object detection and reasoning

3. **Learning from Demonstration**:
   - Record successful executions
   - Fine-tune prompts based on user corrections

4. **Multi-Robot Coordination**:
   - Extend to fleet management
   - Task allocation via AI

5. **Safety Verification**:
   - AI-based collision checking
   - Workspace boundary enforcement

## References

- [Groq Documentation](https://console.groq.com/docs)
- [Groq Python Client](https://github.com/groq/groq-python)
- [Available Models](https://console.groq.com/docs/models)
- [API Rate Limits](https://console.groq.com/docs/rate-limits)

---

**For questions or issues, see README.md or open an issue.**
