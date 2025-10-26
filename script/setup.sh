#!/bin/bash
# Script de configuración inicial para el proyecto n8n con Telegram

set -e

echo "🚀 Configurando proyecto n8n con Telegram..."

# Verificar que Docker esté instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instala Docker primero."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor instala Docker Compose primero."
    exit 1
fi

# Crear directorio de datos si no existe
mkdir -p data

# Copiar archivo de ejemplo de variables de entorno
if [ ! -f .env ]; then
    if [ -f env.example ]; then
        cp env.example .env
        echo "✅ Archivo .env creado desde env.example"
        echo "⚠️  IMPORTANTE: Edita el archivo .env con tus credenciales reales"
    else
        echo "❌ No se encontró env.example"
        exit 1
    fi
else
    echo "✅ Archivo .env ya existe"
fi

# Verificar que las variables críticas estén configuradas
source .env

if [ "$NGROK_AUTHTOKEN" = "tu_token_de_ngrok_aqui" ]; then
    echo "⚠️  ADVERTENCIA: Debes configurar NGROK_AUTHTOKEN en el archivo .env"
fi

if [ "$GIT_REMOTE" = "https://github.com/tu-usuario/tu-repositorio.git" ]; then
    echo "⚠️  ADVERTENCIA: Debes configurar GIT_REMOTE en el archivo .env"
fi

echo "✅ Configuración inicial completada"
echo ""
echo "📋 Próximos pasos:"
echo "1. Edita el archivo .env con tus credenciales reales"
echo "2. Ejecuta: docker-compose up -d"
echo "3. Accede a n8n en: http://localhost:5678"
echo "4. El webhook público estará disponible en la URL que muestre ngrok"













