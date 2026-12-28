@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Lancez d'abord INSTALLER_WINDOWS.bat
  pause
  exit /b 1
)
echo Cette action supprimera toutes les commandes et modifications locales.
choice /C ON /M "Continuer"
if errorlevel 2 exit /b 0
if exist db.sqlite3 del db.sqlite3
"venv\Scripts\python.exe" manage.py migrate
"venv\Scripts\python.exe" manage.py seed_demo
echo Demonstration reinitialisee.
pause
