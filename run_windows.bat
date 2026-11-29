@echo off
rem Double-click to start WiFi X-Ray. Close this window (or click Quit in the page) to stop it.
cd /d "%~dp0"
where python >nul 2>nul && (python -m wifixray %*) || (py -3 -m wifixray %*)
if errorlevel 1 (echo. & echo Python 3.9 or newer is required: https://www.python.org/downloads/ & pause)
