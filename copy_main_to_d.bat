@echo off
setlocal

if not exist "%~dp0main.py" (
    echo Error: main.py was not found next to this batch file.
    exit /b 1
)

if not exist "D:\" (
    echo Error: D:\ drive is not available.
    exit /b 1
)

copy /Y "%~dp0main.py" "D:\main.py"
if errorlevel 1 exit /b 1

echo Copied main.py to D:\main.py
