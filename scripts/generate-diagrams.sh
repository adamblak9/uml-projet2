#!/usr/bin/env bash
# ============================================================
#  Genere tous les diagrammes PlantUML (PNG + SVG) dans diagrams/
#  Pre-requis : Java 17+ dans le PATH. PlantUML est fourni dans tools/plantuml.jar
# ============================================================
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f "tools/plantuml.jar" ]; then
  echo "[ERREUR] tools/plantuml.jar introuvable." >&2
  exit 1
fi
if ! command -v java >/dev/null 2>&1; then
  echo "[ERREUR] Java est introuvable dans le PATH. Installez un JRE/JDK 17+ (https://adoptium.net)." >&2
  exit 1
fi

mkdir -p diagrams

echo "==> Generation des diagrammes PNG..."
java -jar tools/plantuml.jar -charset UTF-8 -tpng -o "$(pwd)/diagrams" plantuml/*.puml

echo "==> Generation des diagrammes SVG..."
java -jar tools/plantuml.jar -charset UTF-8 -tsvg -o "$(pwd)/diagrams" plantuml/*.puml

rm -f diagrams/*.cmapx
echo "Termine : les diagrammes sont dans le dossier diagrams/."
