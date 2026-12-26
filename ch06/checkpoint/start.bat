@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if not exist "start.py" goto missing
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
if not errorlevel 1 goto use_python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
if not errorlevel 1 goto use_py
echo No working Python 3.10+ interpreter found.
echo Please check that python --version works in Command Prompt.
goto failed
:use_python
python start.py %*
goto finished
:use_py
py -3 start.py %*
goto finished
:missing
echo start.py not found. Extract the full ZIP before launching.
goto failed
:finished
set "result=%errorlevel%"
if not "%result%"=="0" echo Program exited with code %result%.
pause
exit /b %result%
:failed
pause
exit /b 1
