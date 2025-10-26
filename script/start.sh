#!/bin/bash
# Script para iniciar el proyecto n8n

set -e

echo "🚀 Iniciando n8n con Telegram..."

# Verificar que el archivo .env existe
if [ ! -f .env ]; then
    echo "❌ No se encontró el archivo .env"
    echo "Ejecuta primero: ./script/setup.sh"
    exit 1
fi

# Crear directorio de datos si no existe
mkdir -p data

# Iniciar los servicios
echo "📦 Iniciando contenedores..."
docker-compose up -d

echo "⏳ Esperando que los servicios estén listos..."
sleep 10

# Verificar que n8n esté funcionando
echo "🔍 Verificando estado de n8n..."
if curl -s http://localhost:5678 > /dev/null; then
    echo "✅ n8n está funcionando en http://localhost:5678"
else
    echo "⚠️  n8n puede estar iniciando aún..."
fi

# Mostrar logs de ngrok para obtener la URL pública
echo "🌐 Obteniendo URL pública de ngrok..."
sleep 5

if curl -s http://localhost:4040/api/tunnels > /dev/null; then
    PUBLIC_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"[^"]*"' | head -1 | cut -d'"' -f4)
    if [ ! -z "$PUBLIC_URL" ]; then
        echo "✅ URL pública: $PUBLIC_URL"
        echo "📝 Usa esta URL para configurar tu bot de Telegram"
    else
        echo "⚠️  No se pudo obtener la URL pública de ngrok"
    fi
else
    echo "⚠️  ngrok puede estar iniciando aún..."
fi

echo ""
echo "🎉 ¡Proyecto iniciado!"
echo "📱 n8n: http://localhost:5678"
echo "🔧 ngrok dashboard: http://localhost:4040"
echo ""
echo "Para ver los logs: docker-compose logs -f"
echo "Para detener: docker-compose down"











