#!/bin/bash
# Para todo lo que enciende arrancar.sh: el programa, la web, Neo4j y Ollama. No cierra Docker Desktop.
# Va dentro de la carpeta MiroFish-Offline. Se lanza con:  ./parar.sh
cd "$(dirname "$0")" || exit 1
CARPETA="$(pwd)"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

pkill -f "$CARPETA/backend/" 2>/dev/null     # el programa y la simulación, si hay una en marcha
pkill -f "$CARPETA/frontend/" 2>/dev/null    # la web
sleep 1
for pid in $(lsof -ti tcp:5001 -sTCP:LISTEN 2>/dev/null); do kill "$pid" 2>/dev/null; done
docker stop mirofish-neo4j >/dev/null 2>&1
pkill -f "ollama serve" 2>/dev/null          # libera la memoria del modelo
echo "Parado. Docker Desktop sigue abierto: ciérralo tú si quieres."
