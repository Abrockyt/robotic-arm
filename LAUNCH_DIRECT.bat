@echo off
REM Direct Python Launcher - Bypasses ros2 CLI

cd /d "%~dp0"

echo.
echo ================================================
echo   Direct Python Launch - Robot Visualization
echo ================================================
echo.
echo Sourcing ROS 2 environment...
call C:\dev\ros2-windows\local_setup.bat
call install\setup.bat

echo.
echo Environment check:
echo AMENT_PREFIX_PATH=%AMENT_PREFIX_PATH%
echo.
echo Launching with Python...
python launch_direct.py

pause
