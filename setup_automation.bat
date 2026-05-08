@echo off
set "TASK_NAME=SecondBrainRecap"
set "BATCH_PATH=c:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\run_pipeline.bat"

echo Creating scheduled task: %TASK_NAME%
schtasks /create /tn "%TASK_NAME%" /tr "\"%BATCH_PATH%\"" /sc daily /st 08:00 /f /rl highest
if %errorlevel% equ 0 (
    echo Task created successfully! It will run daily at 08:00 AM.
) else (
    echo Failed to create task. You may need to run this as Administrator.
)
pause
