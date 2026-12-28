@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Serveur TechStore
if not exist "venv\Scripts\python.exe" (
  echo Le projet n'est pas encore installe.
  echo Lancez d'abord INSTALLER_WINDOWS.bat
  pause
  exit /b 1
)
echo ===============================================
echo TechStore est en cours de lancement...
echo Boutique:  http://127.0.0.1:8000/
echo Dashboard: http://127.0.0.1:8000/dashboard/
echo Admin: admin / admin123
echo Pour arreter: CTRL + C
echo ===============================================
start "" http://127.0.0.1:8000/
"venv\Scripts\python.exe" manage.py runserver
pause
