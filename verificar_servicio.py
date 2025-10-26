#!/usr/bin/env python3
"""
Script para verificar el estado del servicio y mostrar endpoints disponibles
"""

import requests
import json
import time

def verificar_servicio():
    """Verifica si el servicio está corriendo"""
    print("🔍 Verificando estado del servicio...")
    
    endpoints = [
        ("http://localhost:5000/health", "Health Check"),
        ("http://localhost:5000/", "Root"),
        ("http://localhost:5000/analyze", "Analyze (GET)"),
    ]
    
    servicio_activo = False
    
    for url, nombre in endpoints:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {nombre}: OK")
                servicio_activo = True
            else:
                print(f"⚠️ {nombre}: Status {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"❌ {nombre}: No disponible")
        except Exception as e:
            print(f"❌ {nombre}: Error - {e}")
    
    return servicio_activo

def mostrar_endpoints_disponibles():
    """Muestra los endpoints disponibles y cómo usarlos"""
    print("\n📋 ENDPOINTS DISPONIBLES:")
    print("=" * 40)
    
    print("\n1. 🏥 HEALTH CHECK")
    print("   GET http://localhost:5000/health")
    print("   Respuesta: 'ok'")
    
    print("\n2. 🔍 ANÁLISIS DE IMAGEN (JSON)")
    print("   POST http://localhost:5000/analyze")
    print("   Content-Type: application/json")
    print("   Body:")
    print("   {")
    print('     "image": "base64_encoded_image",')
    print('     "format": "base64"')
    print("   }")
    
    print("\n3. 🔍 ANÁLISIS DE IMAGEN (FORM-DATA) - Para Telegram")
    print("   POST http://localhost:5000/analyze")
    print("   Content-Type: multipart/form-data")
    print("   Body:")
    print("   image: [archivo de imagen]")
    
    print("\n4. 📊 RESPUESTA ESPERADA:")
    print("   {")
    print('     "tipo_imagen": "granos_con_fauna_gemini",')
    print('     "analisis_base": { ... },')
    print('     "analisis_hibrido": {')
    print('       "metodos_usados": ["gemini"],')
    print('       "cultivo_detectado": "trigo",')
    print('       "fauna_detectada": true,')
    print('       "gemini": {')
    print('         "objetos": [...],')
    print('         "cultivo_detectado": "trigo",')
    print('         "fauna_detectada": true')
    print('       }')
    print('     }')
    print("   }")

def probar_endpoint_simple():
    """Prueba simple del endpoint de análisis"""
    print("\n🧪 PRUEBA SIMPLE DEL ENDPOINT:")
    print("-" * 30)
    
    try:
        # Crear una imagen simple de prueba
        import numpy as np
        import cv2
        import base64
        from PIL import Image
        import io
        
        # Crear imagen simple
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[:] = (0, 150, 255)  # Amarillo
        cv2.circle(img, (50, 50), 20, (0, 120, 255), -1)  # Círculo
        
        # Convertir a base64
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
        buffer = io.BytesIO()
        img_pil.save(buffer, format='JPEG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Enviar request
        data = {
            "image": img_base64,
            "format": "base64"
        }
        
        print("📤 Enviando imagen de prueba...")
        response = requests.post(
            "http://localhost:5000/analyze",
            json=data,
            timeout=15
        )
        
        if response.status_code == 200:
            resultado = response.json()
            print("✅ Análisis exitoso!")
            
            # Verificar sistema híbrido
            if "analisis_hibrido" in resultado:
                print("🎉 ¡SISTEMA HÍBRIDO DETECTADO!")
                hibrido = resultado["analisis_hibrido"]
                print(f"   Métodos: {hibrido.get('metodos_usados', [])}")
                print(f"   Cultivo: {hibrido.get('cultivo_detectado', 'No detectado')}")
                print(f"   Fauna: {hibrido.get('fauna_detectada', False)}")
            else:
                print("⚠️ Sistema híbrido NO detectado")
            
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error en prueba: {e}")
        return False

def main():
    """Función principal"""
    print("🔧 VERIFICACIÓN DEL SERVICIO DE ANÁLISIS")
    print("=" * 50)
    
    # Verificar servicio
    servicio_ok = verificar_servicio()
    
    if not servicio_ok:
        print("\n❌ El servicio NO está funcionando")
        print("\n📋 Para iniciar el servicio:")
        print("   1. Abre Docker Desktop")
        print("   2. Ejecuta: docker compose up -d")
        print("   3. Espera unos segundos")
        print("   4. Ejecuta este script nuevamente")
        return
    
    # Mostrar endpoints
    mostrar_endpoints_disponibles()
    
    # Prueba simple
    print("\n" + "=" * 50)
    prueba_ok = probar_endpoint_simple()
    
    # Resumen final
    print("\n" + "=" * 50)
    print("📊 RESUMEN FINAL")
    print("=" * 50)
    
    if servicio_ok and prueba_ok:
        print("🎉 ¡SERVICIO COMPLETAMENTE FUNCIONAL!")
        print("📱 Puedes usar el endpoint /analyze para Telegram")
        print("🤖 Sistema híbrido con Gemini 2.0 disponible")
    elif servicio_ok:
        print("⚠️ Servicio funcionando pero con problemas")
        print("🔧 Revisa los logs del contenedor")
    else:
        print("❌ Servicio no disponible")
        print("🚀 Inicia el servicio con Docker")

if __name__ == "__main__":
    main()
