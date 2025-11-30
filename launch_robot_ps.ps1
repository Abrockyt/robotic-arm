# Quick Launch Script for ROS 2 Robot Visualization
# Just run this file: .\launch_robot_ps.ps1

$ErrorActionPreference = "Continue"

Write-Host "=== ROS 2 Robot Visualization Launcher ===" -ForegroundColor Cyan
Write-Host ""

# Change to workspace
Set-Location "C:\Users\abroc\Desktop\Robotic_Arm_Project2\med_delivery_sim"

# Source ROS 2
Write-Host "Sourcing ROS 2 environment..." -ForegroundColor Yellow
& "C:\dev\ros2-windows\local_setup.ps1"

# Source workspace
Write-Host "Sourcing workspace..." -ForegroundColor Yellow
& "install\setup.ps1"

# Check if ros2 command is available
Write-Host ""
Write-Host "Checking ROS 2 installation..." -ForegroundColor Yellow
$ros2Path = (Get-Command ros2 -ErrorAction SilentlyContinue).Source
if ($ros2Path) {
    Write-Host "✓ ROS 2 found at: $ros2Path" -ForegroundColor Green
} else {
    Write-Host "✗ ERROR: ros2 command not found!" -ForegroundColor Red
    Write-Host "Please check your ROS 2 installation" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Launch
Write-Host ""
Write-Host "Launching robot visualization..." -ForegroundColor Green
Write-Host "This will open RViz with the robot model and joint controls" -ForegroundColor Cyan
Write-Host ""

ros2 launch med_robot_description view_robot.launch.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Launch failed with exit code: $LASTEXITCODE" -ForegroundColor Red
}

Read-Host "Press Enter to exit"
