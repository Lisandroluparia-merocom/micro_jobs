#!/usr/bin/env bash

set -euo pipefail

REGISTRY="alcazar:8077"
PROJECT="compai"
IMAGE_NAME="micro-tools"
TAG="latest"
CURRENT_DATE=$(date "+%Y-%m-%d_%H-%M-%S")
FULL_IMAGE_NAME="$REGISTRY/$PROJECT/$IMAGE_NAME:$CURRENT_DATE"
LATEST_IMAGE_NAME="$REGISTRY/$PROJECT/$IMAGE_NAME:$TAG"
COMPOSE_FILE="./docker-compose.yml"

HARBOR_USER="lisandro"
HARBOR_PASSWORD="Lisandro99"

if [ ! -f "$COMPOSE_FILE" ]; then
    echo "Error: no se encontró $COMPOSE_FILE"
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "Advertencia: no existe .env en el proyecto. Se utilizarán variables de entorno existentes."
fi

echo "[1/5] Construyendo imagen Docker: $FULL_IMAGE_NAME"
docker build -t "$FULL_IMAGE_NAME" -t "$LATEST_IMAGE_NAME" .

echo "[2/5] Login en $REGISTRY"
echo "$HARBOR_PASSWORD" | docker login -u "$HARBOR_USER" --password-stdin "$REGISTRY"

echo "[3/5] Pushing $LATEST_IMAGE_NAME"
docker push "$LATEST_IMAGE_NAME"

echo "[4/5] Imagen disponible en Harbor"
IMAGE_NAME="$LATEST_IMAGE_NAME"

echo "[5/5] Despliegue con Docker Compose"
docker pull "$LATEST_IMAGE_NAME"
docker compose -f "$COMPOSE_FILE" up -d

echo ""
echo "Microservicio desplegado: $LATEST_IMAGE_NAME"
echo "Disponible en: http://localhost:7202"
echo "Docs: http://localhost:7202/docs"
echo ""
echo "Logs -> docker compose logs -f micro-tools"
