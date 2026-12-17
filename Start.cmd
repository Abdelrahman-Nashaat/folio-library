@echo off
cd /d "%~dp0"
if not exist vendor\flask\__init__.py python -m pip install --target vendor -r requirements.txt
python -B app.py %1
if errorlevel 1 pause
