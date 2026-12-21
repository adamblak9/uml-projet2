@echo off
rem ============================================================
rem  Genere les diagrammes de l'extension facultative (EXT01 a EXT08)
rem  PNG + SVG dans extension\diagrams\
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

if not exist "extension\diagrams" mkdir "extension\diagrams"

echo ==^> Generation des diagrammes de l'extension (PNG)...
java -jar tools\plantuml.jar -charset UTF-8 -tpng -o "%CD%\extension\diagrams" extension\plantuml\*.puml
if errorlevel 1 (
  echo [ERREUR] Echec de la generation PNG de l'extension.
  exit /b 1
)

echo ==^> Generation des diagrammes de l'extension (SVG)...
java -jar tools\plantuml.jar -charset UTF-8 -tsvg -o "%CD%\extension\diagrams" extension\plantuml\*.puml
if errorlevel 1 (
  echo [ERREUR] Echec de la generation SVG de l'extension.
  exit /b 1
)

del /q "extension\diagrams\*.cmapx" >nul 2>nul
echo Termine : les diagrammes de l'extension sont dans le dossier extension\diagrams\.
endlocal
