@echo off
setlocal
cd /d "%~dp0"
title AliSimulator - newest firmware

if not exist "dumps\newest.abs" (
    echo ERROR: dumps\newest.abs is missing.
    goto :fail
)
if not exist "dumps\newest.abs.json" (
    echo ERROR: dumps\newest.abs.json is missing. It is needed for the remote.
    goto :fail
)
if not exist "src\tv_gui.py" (
    echo ERROR: simulator source files are missing. Extract the complete package.
    goto :fail
)
if not exist "requirements.txt" (
    echo ERROR: requirements.txt is missing. Extract the complete package.
    goto :fail
)

if not exist ".venv\Scripts\python.exe" (
    echo Checking for Python 3.10 or newer...
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
        if not errorlevel 1 (
            echo Creating the local Python environment...
            py -3 -m venv .venv
            if errorlevel 1 goto :venv_error
            goto :venv_ready
        )
    )
    where python >nul 2>&1
    if errorlevel 1 goto :no_python
    python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
    if errorlevel 1 goto :no_python
    echo Creating the local Python environment...
    python -m venv .venv
    if errorlevel 1 goto :venv_error
)
:venv_ready
set "PYTHON=%CD%\.venv\Scripts\python.exe"
"%PYTHON%" -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo ERROR: The local Python environment is broken or older than Python 3.10.
    echo Install Python 3.10 or newer, delete the .venv folder, and run this file again.
    goto :fail
)
"%PYTHON%" -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python Tkinter is missing. Install Python with Tcl/Tk enabled.
    echo Then delete this folder's .venv directory and run this file again.
    goto :fail
)
"%PYTHON%" -c "import unicorn, capstone, numpy, PIL" >nul 2>&1
if errorlevel 1 (
    echo Installing required Python packages. Internet access is needed for this step...
    "%PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 goto :install_error
)
"%PYTHON%" -c "import tkinter, unicorn, capstone, numpy, PIL" >nul 2>&1
if errorlevel 1 goto :install_error
"%PYTHON%" -c "import hashlib,json,sys; p='dumps/newest.abs'; d=json.load(open(p+'.json',encoding='utf-8')); sys.exit(0 if hashlib.sha256(open(p,'rb').read()).hexdigest()==d['image']['sha256'] else 1)"
if errorlevel 1 (
    echo ERROR: newest.abs does not match its remote profile. Extract the original package again.
    goto :fail
)
echo Starting newest.abs with the automatic remote profile...
set "ALISIM_ENGINE=unicorn"
"%PYTHON%" "src\tv_gui.py" "%CD%\dumps\newest.abs"
if errorlevel 1 goto :fail
exit /b 0

:no_python
echo ERROR: Python 3.10 or newer was not found.
echo Install Python from https://www.python.org/downloads/windows/ with Tcl/Tk and the launcher enabled.
goto :fail
:venv_error
echo ERROR: Could not create the local environment. Check the Python installation and folder permissions.
goto :fail
:install_error
echo ERROR: Package installation failed. Check your internet connection and Python installation.
:fail
echo.
echo Simulator could not start. Review the message above and try again.
pause
exit /b 1
