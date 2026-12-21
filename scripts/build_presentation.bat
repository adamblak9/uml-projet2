@echo off
rem ============================================================
rem  Reconstruit la presentation PowerPoint du projet
rem  presentation\Presentation_UML_Location_Voitures.pptx (+ PDF si PowerPoint est disponible)
rem  Prerequis : Python 3.9+ et les modules Markdown, python-pptx, Pillow
rem               (python -m pip install -r scripts\requirements.txt)
rem ============================================================
setlocal
cd /d "%~dp0.."

where python >nul 2>nul
if errorlevel 1 (
  echo [ERREUR] Python est introuvable dans le PATH. Installez Python 3.9+ ^(https://www.python.org^).
  exit /b 1
)

python -c "import pptx, PIL" >nul 2>nul
if errorlevel 1 (
  echo [INFO] Installation des modules Python requis...
  python -m pip install -r scripts\requirements.txt
  if errorlevel 1 (
    echo [ERREUR] Installation impossible. Executez : python -m pip install -r scripts\requirements.txt
    exit /b 1
  )
)

python scripts\build_presentation.py --pdf
if errorlevel 1 (
  echo [ERREUR] Echec de la generation de la presentation.
  exit /b 1
)
echo Termine : presentation PowerPoint et PDF dans le dossier presentation\.
endlocal
