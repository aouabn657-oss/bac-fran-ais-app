@echo off
TITLE Application Bac Francais
COLOR 0A

:: %~dp0 change le dossier de travail pour qu'il soit toujours 
:: dans le dossier actuel, peu importe ou vous l'avez deplace !
cd /d "%~dp0"

echo ==================================================
echo   DEMARRAGE DE L'APPLICATION BAC FRANCAIS
echo ==================================================
echo.
echo Veuillez patienter, chargement en cours...
echo.

python -m streamlit run app.py

if errorlevel 1 (
    echo.
    echo [ERREUR] L'application ne s'est pas lancee correctement.
    echo Verifiez que Python est bien installe sur ce PC.
    pause
)
