@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Installation TechStore

echo ===============================================
echo        Installation de TechStore Django
echo ===============================================

where py >nul 2>nul
if %errorlevel%==0 (
  set "PYTHON_CMD=py -3"
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo ERREUR: Python n'est pas installe ou absent du PATH.
    echo Installez Python puis relancez ce fichier.
    pause
    exit /b 1
  )
  set "PYTHON_CMD=python"
)

if not exist "venv\Scripts\python.exe" (
  echo [1/5] Creation de l'environnement virtuel...
  %PYTHON_CMD% -m venv venv
  if errorlevel 1 goto :error
) else (
  echo [1/5] Environnement virtuel deja present.
)

echo [2/5] Mise a jour de pip...
"venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error

echo [3/5] Installation de Django...
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [4/5] Preparation de la base de donnees...
"venv\Scripts\python.exe" manage.py makemigrations store
if errorlevel 1 goto :error
"venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto :error

echo [5/5] Creation des donnees de demonstration...
"venv\Scripts\python.exe" manage.py seed_demo
if errorlevel 1 goto :error

echo.
echo ===============================================
echo INSTALLATION TERMINEE AVEC SUCCES
echo Lancez ensuite LANCER_TECHSTORE.bat
echo Admin: admin / admin123
echo Client: client / client123
echo ===============================================
pause
exit /b 0

:error
echo.
echo ERREUR pendant l'installation.
echo Copiez le message affiche et envoyez-le pour correction.
pause
exit /b 1
