#!/bin/sh
# Example: three promises of the Dockerfile checked on the real images
set -eu

# Good: production does not run as root
uid=$(docker compose run --rm --no-deps -T api id -u 2>/dev/null)
[ "$uid" = "10001" ] || { echo "the prod target runs as user $uid"; exit 1; }

# Good: test tools stay out of the production image
if docker compose run --rm --no-deps -T api /app/.venv/bin/python -c "import pytest" 2>/dev/null; then
    echo "pytest is in the production image"
    exit 1
fi

# Good: a changed line of code does not reinstall the dependencies
work=$(mktemp -d)
cp -R Dockerfile .dockerignore pyproject.toml uv.lock src "$work"/
docker build -q --target prod -t devx-engineer-02-cache-check "$work" >/dev/null
echo "# edit" >>"$work/src/my_api/main.py"
log=$(docker build --progress=plain --target prod -t devx-engineer-02-cache-check "$work" 2>&1)
rm -rf "$work"
docker rmi -f devx-engineer-02-cache-check >/dev/null
echo "$log" | grep -A1 "uv sync --frozen --no-install-project --no-dev" | grep -q CACHED || { echo "the dependency layer was rebuilt for one line of code"; exit 1; }
echo "prod image: non-root, no test tools, dependency layer reused"
