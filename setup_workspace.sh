#!/bin/bash
# Setup script for med_delivery_sim workspace (Linux/macOS)

set -e

echo "========================================"
echo "med_delivery_sim Setup Script"
echo "========================================"
echo ""

# Check if ROS 2 is installed
if ! command -v ros2 &> /dev/null; then
    echo "ERROR: ROS 2 not found in PATH!"
    echo "Please source your ROS 2 installation first."
    echo "Example: source /opt/ros/humble/setup.bash"
    exit 1
fi

echo "[1/5] Checking ROS 2 installation..."
ros2 --version
echo ""

echo "[2/5] Installing system dependencies..."
sudo apt update
sudo apt install -y \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher-gui \
    ros-humble-xacro \
    ros-humble-rviz2 \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-ros2-control \
    ros-humble-ros2-controllers \
    python3-pip
echo ""

echo "[3/5] Installing Python dependencies..."
pip3 install -r requirements.txt
echo ""

echo "[4/5] Setting up AI assistant configuration..."
if [ ! -f src/ai_robot_assistant/.env ]; then
    cp src/ai_robot_assistant/.env.example src/ai_robot_assistant/.env
    echo "Created .env file from template"
    echo "IMPORTANT: Edit src/ai_robot_assistant/.env to add your Groq API key!"
else
    echo ".env file already exists"
fi
echo ""

echo "[5/5] Building workspace..."
colcon build --symlink-install
echo ""

echo "========================================"
echo "Setup complete!"
echo "========================================"
echo ""
echo "Next Steps:"
echo "1. Source the workspace:"
echo "   source install/setup.bash"
echo ""
echo "2. (Optional) Configure Groq API:"
echo "   - Edit src/ai_robot_assistant/.env"
echo "   - Add your GROQ_API_KEY"
echo ""
echo "3. Launch the demo:"
echo "   ros2 launch med_delivery_sim demo_pick_place.launch.py"
echo ""
echo "For more information, see README.md"
echo "========================================"
