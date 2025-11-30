@echo off
REM Setup script for med_delivery_sim workspace (Windows)

echo ========================================
echo med_delivery_sim Setup Script
echo ========================================
echo.

REM Check if ROS 2 is installed
where ros2 >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: ROS 2 not found in PATH!
    echo Please source your ROS 2 installation first.
    echo Example: call C:\dev\ros2-windows\setup.bat
    pause
    exit /b 1
)

echo [1/5] Checking ROS 2 installation...
ros2 --version
echo.

echo [2/5] Installing Python dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Some Python packages failed to install
    echo You may need to install them manually
)
echo.

echo [3/5] Setting up AI assistant configuration...
if not exist src\ai_robot_assistant\.env (
    copy src\ai_robot_assistant\.env.example src\ai_robot_assistant\.env
    echo Created .env file from template
    echo IMPORTANT: Edit src\ai_robot_assistant\.env to add your Groq API key!
) else (
    echo .env file already exists
)
echo.

echo [4/5] Building workspace...
colcon build --symlink-install
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Build failed!
    pause
    exit /b 1
)
echo.

echo [5/5] Setup complete!
echo.
echo ========================================
echo Next Steps:
echo ========================================
echo 1. Source the workspace:
echo    . install\setup.ps1
echo.
echo 2. (Optional) Configure Groq API:
echo    - Edit src\ai_robot_assistant\.env
echo    - Add your GROQ_API_KEY
echo.
echo 3. Launch the demo:
echo    ros2 launch med_delivery_sim demo_pick_place.launch.py
echo.
echo For more information, see README.md
echo ========================================
echo.
pause
