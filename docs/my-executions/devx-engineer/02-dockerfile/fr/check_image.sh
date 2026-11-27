#!/bin/sh
# Exemple : trois promesses du Dockerfile vérifiées sur les vraies images
set -eu

# Bien : la production ne tourne pas en root
uid=$(docker compose run --rm --no-deps -T api id -u 2>/dev/null)
[ "$uid" = "10001" ] || { echo "la cible prod tourne avec l'utilisateur $uid"; exit 1; }

# Bien : les outils de test restent hors de l'image de production
if docker compose run --rm --no-deps -T api /app/.venv/bin/python -c "import pytest" 2>/dev/null; then
    echo "pytest est présent dans l'image de production"
    exit 1
fi

# Bien : une ligne de code modifiée ne réinstalle pas les dépendances
work=$(mktemp -d)
cp -R Dockerfile .dockerignore pyproject.toml uv.lock src "$work"/
docker build -q --target prod -t devx-engineer-02-cache-check "$work" >/dev/null
echo "# edit" >>"$work/src/my_api/main.py"
log=$(docker build --progress=plain --target prod -t devx-engineer-02-cache-check "$work" 2>&1)
rm -rf "$work"
docker rmi -f devx-engineer-02-cache-check >/dev/null
echo "$log" | grep -A1 "uv sync --frozen --no-install-project --no-dev" | grep -q CACHED || { echo "la couche des dépendances a été reconstruite pour une ligne de code"; exit 1; }
echo "image prod : non root, sans outils de test, couche des dépendances réutilisée"
