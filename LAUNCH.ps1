# One-line launcher that works
# Run this in PowerShell: .\LAUNCH.ps1

Write-Host "Starting ROS 2 Robot Visualization..." -ForegroundColor Cyan
Write-Host ""

try {
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
    
    Write-Host "Loading ROS 2 environment..." -ForegroundColor Yellow
    . C:\dev\ros2-windows\local_setup.ps1
    
    Write-Host "Changing to workspace directory..." -ForegroundColor Yellow
    Set-Location C:\Users\abroc\Desktop\Robotic_Arm_Project2\med_delivery_sim
    
    Write-Host "Loading workspace..." -ForegroundColor Yellow
    . install\setup.ps1
    
    Write-Host ""
    Write-Host "Launching robot visualization..." -ForegroundColor Green
    Write-Host ""
    
    ros2 launch med_robot_description view_robot.launch.py
    
} catch {
    Write-Host ""
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
}

Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
