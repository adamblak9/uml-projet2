#!/usr/bin/env bash
# ============================================================
#  Genere les diagrammes de l'extension facultative (EXT01 a EXT08)
#  PNG + SVG dans extension/diagrams/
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

mkdir -p extension/diagrams

echo "==> Generation des diagrammes de l'extension (PNG)..."
java -jar tools/plantuml.jar -charset UTF-8 -tpng -o "$(pwd)/extension/diagrams" extension/plantuml/*.puml

echo "==> Generation des diagrammes de l'extension (SVG)..."
java -jar tools/plantuml.jar -charset UTF-8 -tsvg -o "$(pwd)/extension/diagrams" extension/plantuml/*.puml

rm -f extension/diagrams/*.cmapx
echo "Termine : les diagrammes de l'extension sont dans le dossier extension/diagrams/."
