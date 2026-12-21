@echo off
rem ============================================================
rem  Genere tous les diagrammes PlantUML (PNG + SVG) dans diagrams\
rem  Pre-requis : Java 17+ dans le PATH. PlantUML est fourni dans tools\plantuml.jar
rem ============================================================
setlocal
cd /d "%~dp0.."

if not exist "tools\plantuml.jar" (
  echo [ERREUR] tools\plantuml.jar introuvable.
  exit /b 1
)
where java >nul 2>nul
if errorlevel 1 (
  echo [ERREUR] Java est introuvable dans le PATH. Installez un JRE/JDK 17+ ^(https://adoptium.net^).
  exit /b 1
)

if not exist "diagrams" mkdir "diagrams"

echo ==^> Generation des diagrammes PNG...
java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "%CD%\diagrams" plantuml\*.puml
if errorlevel 1 (
  echo [ERREUR] Echec de la generation PNG.
  exit /b 1
)

echo ==^> Generation des diagrammes SVG...
java -jar tools\plantuml.jar -charset UTF-8 -tsvg -o "%CD%\diagrams" plantuml\*.puml
if errorlevel 1 (
  echo [ERREUR] Echec de la generation SVG.
  exit /b 1
)

del /q "diagrams\*.cmapx" >nul 2>nul
echo Termine : les diagrammes sont dans le dossier diagrams\.
endlocal
