@echo off
cd /d "%~dp0"

echo =========================================
echo Starting Second Brain KMS Pipeline...
echo %date% %time%
echo =========================================

set VENV_PYTHON="c:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\venv\Scripts\python.exe"
set SCRIPTS_DIR="c:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\pipeline_scripts"

echo [1/5] Running Stage 1: Staging files...
%VENV_PYTHON% %SCRIPTS_DIR%\01_stage_files.py
if %errorlevel% neq 0 (
    echo Error in Stage 1
    exit /b %errorlevel%
)

echo [2/5] Running Stage 1b: Staging screen text...
%VENV_PYTHON% %SCRIPTS_DIR%\01b_stage_screen_text.py
if %errorlevel% neq 0 (
    echo Error in Stage 1b
    exit /b %errorlevel%
)

echo [3/5] Running Stage 2: Kimi Extraction...
%VENV_PYTHON% %SCRIPTS_DIR%\02_run_kimi_extraction.py
if %errorlevel% neq 0 (
    echo Error in Stage 2
    exit /b %errorlevel%
)

echo [4/5] Running Stage 3: Validation...
%VENV_PYTHON% %SCRIPTS_DIR%\03_validate_json.py
if %errorlevel% neq 0 (
    echo Error in Stage 3
    exit /b %errorlevel%
)

echo [5/5] Running Stage 4: Embed and Ingest...
%VENV_PYTHON% %SCRIPTS_DIR%\04_embed_and_ingest.py
if %errorlevel% neq 0 (
    echo Error in Stage 4
    exit /b %errorlevel%
)

echo [6/6] Running Stage 5: Send Daily Recap Email...
%VENV_PYTHON% %SCRIPTS_DIR%\05_send_daily_recap.py
if %errorlevel% neq 0 (
    echo Warning: Daily recap email failed (non-fatal error, continuing)
)

echo =========================================
echo Pipeline finished successfully.
echo =========================================
