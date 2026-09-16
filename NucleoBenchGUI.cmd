@echo off
setlocal

set "PROJECT_ROOT=%~dp0"
set "GUI_PYTHON=%PROJECT_ROOT%.venv\Scripts\pythonw.exe"

if not exist "%GUI_PYTHON%" (
    echo The NucleoBench Python environment was not found.
    echo Expected: %GUI_PYTHON%
    echo.
    echo Run tools\setup\setup_environment.py or reinstall the project environment.
    pause
    exit /b 1
)

start "NucleoBench" /D "%PROJECT_ROOT%" "%GUI_PYTHON%" -m gui.main
