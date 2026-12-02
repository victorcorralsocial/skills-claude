#!/bin/bash
# Arranca MiroFish-Offline en tu Mac: Ollama (la IA), Neo4j (la memoria, en Docker), el programa y la web.
# Va dentro de la carpeta MiroFish-Offline. Se lanza con:  ./arrancar.sh
# Para pararlo:  ./parar.sh   (cierra antes lo que no uses: necesita memoria)
cd "$(dirname "$0")" || exit 1
CARPETA="$(pwd)"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p logs

if [ ! -x backend/.venv/bin/python ] || [ ! -d frontend/node_modules ] || [ ! -f .env ]; then
  echo "Falta algo de la instalación (backend/.venv, frontend/node_modules o .env). Repite los pasos de la guía."
  exit 1
fi

# 1. Docker Desktop
if ! docker info >/dev/null 2>&1; then
  echo "Abriendo Docker Desktop…"
  open -a Docker
  for i in $(seq 1 90); do docker info >/dev/null 2>&1 && break; sleep 2; done
  docker info >/dev/null 2>&1 || { echo "Docker no arranca. Ábrelo a mano y vuelve a lanzar ./arrancar.sh"; exit 1; }
fi

# 2. Ollama, con la memoria de conversación a 8.192 tokens (si no, recorta los textos largos)
if curl -s -o /dev/null http://localhost:11434; then
  echo "Ollama ya estaba abierto: lo uso tal cual."
else
  OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 OLLAMA_NUM_PARALLEL=2 \
    nohup ollama serve > logs/ollama.log 2>&1 &
  for i in $(seq 1 30); do curl -s -o /dev/null http://localhost:11434 && break; sleep 1; done
fi

# 3. Neo4j en Docker (la primera vez crea el contenedor; después solo lo enciende)
if ! docker start mirofish-neo4j >/dev/null 2>&1; then
  echo "Creando Neo4j en Docker (la primera vez tarda un poco)…"
  docker run -d --name mirofish-neo4j -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/mirofish -e 'NEO4J_PLUGINS=["apoc"]' \
    -e NEO4J_server_memory_heap_max__size=1G -e NEO4J_server_memory_pagecache_size=512M \
    neo4j:5.18-community >/dev/null || { echo "No he podido crear Neo4j. ¿Está Docker Desktop abierto?"; exit 1; }
fi
echo "Esperando a Neo4j…"
for i in $(seq 1 90); do
  curl -s -o /dev/null http://localhost:7474 && nc -z localhost 7687 2>/dev/null && break
  sleep 2
done
sleep 3

# 4. El programa (backend, puerto 5001) y la web (puerto 3000, o el siguiente libre si 3000 está ocupado)
if ! curl -s -o /dev/null http://localhost:5001/health; then
  (cd backend && nohup "$CARPETA/backend/.venv/bin/python" "$CARPETA/backend/run.py" > ../logs/backend.log 2>&1 &)
fi
if ! pgrep -f "$CARPETA/frontend/" >/dev/null; then
  : > logs/frontend.log
  (cd frontend && BROWSER=none NO_COLOR=1 nohup npm run dev > ../logs/frontend.log 2>&1 &)
fi
WEB=""
for i in $(seq 1 90); do
  WEB=$(grep -o 'http://localhost:[0-9]*' logs/frontend.log 2>/dev/null | head -1)
  [ -n "$WEB" ] && curl -s -o /dev/null http://localhost:5001/health && curl -s -o /dev/null "$WEB" && break
  sleep 1
done
if ! curl -s -o /dev/null http://localhost:5001/health; then
  echo "El programa no ha arrancado. Mira el final de logs/backend.log"; exit 1
fi
if [ -z "$WEB" ]; then
  echo "La web no ha arrancado. Mira el final de logs/frontend.log"; exit 1
fi

[ -z "$NO_ABRIR" ] && open "$WEB"
echo "MiroFish está en $WEB · para pararlo: ./parar.sh"
