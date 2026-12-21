@echo off
rem ============================================================
rem  Reconstruit le dossier d'extension facultative (partie 8 : IA)
rem  HTML autonome + PDF dans extension\rapport\
rem  Prerequis : Python 3.9+ et le module Markdown (python -m pip install -r scripts\requirements.txt)
rem ============================================================
setlocal
cd /d "%~dp0.."

where python >nul 2>nul
if errorlevel 1 (
  echo [ERREUR] Python est introuvable dans le PATH. Installez Python 3.9+ ^(https://www.python.org^).
  exit /b 1
)

python -c "import markdown" >nul 2>nul
if errorlevel 1 (
  echo [INFO] Installation du module Markdown...
  python -m pip install -r scripts\requirements.txt
  if errorlevel 1 (
    echo [ERREUR] Installation de Markdown impossible. Executez : python -m pip install -r scripts\requirements.txt
    exit /b 1
  )
)

python scripts\build_report.py --extension --pdf
if errorlevel 1 (
  echo [ERREUR] Echec de la generation du dossier d'extension.
  exit /b 1
)
echo Termine : dossier d'extension HTML et PDF dans extension\rapport\.
endlocal
