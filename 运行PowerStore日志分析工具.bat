@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
python powerstore_service_data_analyzer.py
pause
