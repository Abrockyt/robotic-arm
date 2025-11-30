@echo off
REM ROS 2 Environment Setup and Launch Helper

cd /d C:\Users\abroc\Desktop\Robotic_Arm_Project2\med_delivery_sim

echo Sourcing ROS 2 environment...
call C:\dev\ros2-windows\local_setup.bat

echo Sourcing workspace...
call install\setup.bat

echo.
echo Checking ros2 command...
where ros2 >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: ros2 command not found in PATH
    echo Please ensure ROS 2 is properly installed
    pause
    exit /b 1
)

echo ROS 2 environment loaded successfully
echo.
echo Launching robot visualization...
python -m launch.launch med_robot_description view_robot.launch.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Launch failed with error code %ERRORLEVEL%
    echo Trying alternative method...
    echo.
    C:\dev\ros2-windows\Scripts\ros2.exe launch med_robot_description view_robot.launch.py
)

pause
