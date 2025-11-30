@echo off
SETLOCAL EnableDelayedExpansion

REM ============================================
REM ROS 2 Robot Visualization Launcher
REM ============================================

cd /d "%~dp0"

echo.
echo ================================================
echo   ROS 2 Medical Delivery Robot Visualization
echo ================================================
echo.

REM Source ROS 2 environment
echo [1/3] Loading ROS 2 environment...
call C:\dev\ros2-windows\local_setup.bat
if !ERRORLEVEL! NEQ 0 (
    echo    Warning: Some ROS 2 components may not be available
)

REM Source workspace
echo [2/3] Loading workspace...
call install\setup.bat
if !ERRORLEVEL! NEQ 0 (
    echo    ERROR: Failed to load workspace
    goto :error
)

REM Launch with full path to avoid PATH issues
echo [3/3] Launching RViz...
echo.
echo Opening RViz with robot model and joint controls...
echo (This may take a few moments)
echo.

"%SystemRoot%\System32\cmd.exe" /c "C:\dev\ros2-windows\Scripts\ros2.exe launch med_robot_description view_robot.launch.py"

if !ERRORLEVEL! EQU 0 (
    echo.
    echo Launch completed successfully!
    goto :end
) else (
    echo.
    echo Launch failed. Trying direct Python execution...
    python -c "from launch import LaunchService; from launch.launch_description_sources import PythonLaunchDescriptionSource; from ament_index_python.packages import get_package_share_directory; import os; pkg = get_package_share_directory('med_robot_description'); ls = LaunchService(); ls.include_launch_description(PythonLaunchDescriptionSource(os.path.join(pkg, 'launch', 'view_robot.launch.py'))); ls.run()"
    goto :error
)

:error
echo.
echo ================================================
echo   ERROR: Launch failed
echo ================================================
echo.
echo Troubleshooting steps:
echo 1. Make sure ROS 2 is properly installed
echo 2. Try rebuilding: colcon build --symlink-install
echo 3. Check that Python is in PATH
echo.
pause
exit /b 1

:end
echo.
pause
exit /b 0
