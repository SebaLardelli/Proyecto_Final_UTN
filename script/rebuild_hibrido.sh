#!/bin/bash
# Script para reconstruir el contenedor con el sistema híbrido

echo "🔧 RECONSTRUYENDO CONTENEDOR CON SISTEMA HÍBRIDO"
echo "=============================================="

# Detener contenedores existentes
echo "🛑 Deteniendo contenedores existentes..."
docker-compose down

# Eliminar imagen anterior para forzar reconstrucción
echo "🗑️ Eliminando imagen anterior..."
docker rmi proyecto-ia-agro-vision-service 2>/dev/null || true

# Reconstruir con --no-cache para asegurar instalación completa
echo "🔨 Reconstruyendo contenedor con dependencias híbridas..."
docker-compose build --no-cache vision-service

# Verificar que se construyó correctamente
if [ $? -eq 0 ]; then
    echo "✅ Contenedor reconstruido exitosamente"
    
    # Iniciar servicios
    echo "🚀 Iniciando servicios..."
    docker-compose up -d
    
    # Esperar un momento para que los servicios se inicien
    sleep 5
    
    # Verificar que el servicio esté funcionando
    echo "🔍 Verificando servicio..."
    curl -s http://localhost:5000/health
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "🎉 ¡SISTEMA HÍBRIDO INSTALADO Y FUNCIONANDO!"
        echo "🤖 Gemini 2.0 + HuggingFace + OpenCV disponibles"
        echo "📱 Puedes enviar imágenes desde Telegram para probar"
    else
        echo "❌ Error: El servicio no responde"
        echo "📋 Revisa los logs con: docker-compose logs vision-service"
    fi
else
    echo "❌ Error: Falló la reconstrucción del contenedor"
    echo "📋 Revisa los logs de construcción"
fi
