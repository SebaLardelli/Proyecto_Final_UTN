#!/bin/bash
# Script para detener el proyecto n8n

set -e

echo "🛑 Deteniendo n8n..."

# Detener todos los servicios
docker-compose down

echo "✅ Servicios detenidos"
echo ""
echo "Para limpiar completamente (eliminar volúmenes):"
echo "docker-compose down -v"











