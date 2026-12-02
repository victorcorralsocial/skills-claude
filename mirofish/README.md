# MiroFish en tu ordenador, gratis

No es una skill: son las piezas para usar [MiroFish-Offline](https://github.com/nikmcfly/MiroFish-Offline) (AGPL-3.0), la versión de [MiroFish](https://github.com/666ghj/MiroFish) que funciona entera en tu ordenador, sin claves ni cuentas. Le das un documento con tu idea de negocio, se inventa a la gente que la rodea (clientes, competencia, una asociación, Hacienda…), la suelta en un Twitter y un foro de mentira a discutir y al final te deja un informe y te deja hablar con cualquiera de ellos.

## Qué hay aquí
- `plantilla-tu-idea.md`: el documento para rellenar con tu idea, con cada persona y organización con nombre. Debajo, la pregunta para pegar en MiroFish.
- `ejemplo-gestoria-whatsapp.md`: el que usé yo (una gestoría por WhatsApp inventada, a 29 € al mes).
- `arrancar.sh` y `parar.sh`: encienden y apagan todo (Ollama, Neo4j en Docker, el programa y la web). Van dentro de la carpeta `MiroFish-Offline`. Solo para Mac.

## Lo que hace falta
Un Mac con chip de Apple (M1 o posterior) y 16 GB de memoria o más, unos 8 GB libres de disco, [Homebrew](https://brew.sh) y [Docker Desktop](https://www.docker.com/products/docker-desktop/). Probado en un Mac M4 con 24 GB.

## Cómo se instala
La guía tiene los pasos y un mensaje para pegar en Claude Code que lo instala solo. A mano, desde la carpeta donde lo quieras:

```bash
brew install uv ollama            # y node, si no lo tienes
ollama serve > /dev/null 2>&1 &
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
git clone https://github.com/nikmcfly/MiroFish-Offline.git
cd MiroFish-Offline
cp .env.example .env
sed -i '' 's/^LLM_MODEL_NAME=.*/LLM_MODEL_NAME=qwen2.5:7b/' .env
docker pull neo4j:5.18-community
(cd backend && uv sync --python 3.11)
npm run setup
curl -fsSLO https://github.com/victorcorralsocial/skills-claude/releases/download/v26/arrancar.sh
curl -fsSLO https://github.com/victorcorralsocial/skills-claude/releases/download/v26/parar.sh
chmod +x arrancar.sh parar.sh
pkill -f "ollama serve"
./arrancar.sh
```

Neo4j tiene que ser la 5.18 o más nueva: con la 5.15 que pone el README original falla la búsqueda ([issue #9](https://github.com/nikmcfly/MiroFish-Offline/issues/9)).
