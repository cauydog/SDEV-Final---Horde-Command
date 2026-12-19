@echo off
cd /d "%~dp0"
py horde_command.py
if errorlevel 1 (
  echo.
  echo Horde Command could not start. Check Python installation.
  pause
)
