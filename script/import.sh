#!/usr/bin/env bash
set -e

echo ">> Importando workflows desde /data/import (si existen)..."
# Importa todos los workflows *.json
if compgen -G "/data/import/*.json" > /dev/null; then
  # Reemplazar si existe uno con el mismo nombre
  npx --yes n8n import:workflow --input=/data/import --separate --overwrite;
else
  echo "No se encontraron archivos .json en /data/import"
fi

# Si tuvieras credenciales exportadas en JSON, podrías importarlas así:
# if compgen -G "/data/import/credentials/*.json" > /dev/null; then
#   npx --yes n8n import:credentials --input=/data/import/credentials --separate --overwrite;
# fi

echo ">> Import terminado."
