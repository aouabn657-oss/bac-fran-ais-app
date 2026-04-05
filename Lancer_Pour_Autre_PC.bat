@echo off
TITLE Application Bac Francais
COLOR 0A

cd /d "%~dp0"

echo ==================================================
echo   DEMARRAGE DE L'APPLICATION BAC FRANCAIS
echo ==================================================
echo.
echo Verification et installation des outils necessaires...
python -m pip install -r requirements.txt

echo.
echo Lancement de l'application...
python -m streamlit run app.py

if errorlevel 1 (
    echo.
    echo [ERREUR] Impossible de lancer l'application. 
    echo Veuillez verifier que PYTHON est bien installe sur votre PC.
    echo Vous pouvez le telecharger sur python.org
    pause
)
