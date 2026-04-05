@echo off
TITLE Lancement Bac Francais Helper
COLOR 0A

echo ==================================================
echo   DEMARRAGE DE L'APPLICATION (MODE DEPANNAGE)
echo ==================================================
echo.

REM Define python path explicitly
SET PYTHON_PATH="C:\Users\Clone\AppData\Local\Python\pythoncore-3.14-64\python.exe"

echo 1. Verification de Python...

if exist %PYTHON_PATH% (
    echo [OK] Python trouve a : %PYTHON_PATH%
) else (
    echo [ERREUR] Python introuvable !
    pause
    exit
)

echo.
echo 2. Installation des dependances...
%PYTHON_PATH% -m pip install streamlit pandas
if errorlevel 1 (
    echo [ATTENTION] Erreur lors de l'installation des librairies.
    echo On tente quand meme de lancer l'application...
)

echo.
echo 3. Lancement de App.py...
cd /d "%~dp0"
%PYTHON_PATH% -m streamlit run app.py

if errorlevel 1 (
    echo.
    echo [CRASH] L'application s'est fermee avec une erreur.
    echo Veuillez lire le message ci-dessus.
)

pause
