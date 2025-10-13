@echo off
REM Launch VISUALIZER without console window
REM This batch file uses pythonw.exe which runs Python without opening a terminal
REM The UI will appear directly with no terminal window

cd /d "%~dp0"
start "" pythonw.exe scripts\simple_launch.py
