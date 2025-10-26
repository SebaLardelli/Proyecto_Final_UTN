#!/usr/bin/env python3
"""
Script para probar los endpoints del sistema híbrido
"""

import requests
import json
import base64
import numpy as np
import cv2
from PIL import Image
import io

def crear_imagen_prueba():
    """Crea una imagen de prueba con fauna simulada"""
    img = np.zeros((400, 600, 3), dtype=np.uint8)
    
    # Fondo de granos (amarillo)
    img[50:350, 50:550] = (0, 150, 255)  # Amarillo
    
    # Granos individuales (círculos)
    cv2.circle(img, (150, 120), 15, (0, 120, 255), -1)  # Grano 1
    cv2.circle(img, (200, 180), 18, (0, 140, 255), -1)  # Grano 2
    cv2.circle(img, (300, 150), 16, (0, 130, 255), -1)  # Grano 3
    cv2.circle(img, (400, 200), 17, (0, 135, 255), -1)  # Grano 4
    
    # Paloma simulada (gris)
    cv2.circle(img, (250, 100), 25, (100, 100, 100), -1)  # Cuerpo
    cv2.circle(img, (240, 85), 8, (120, 120, 120), -1)   # Cabeza
    cv2.circle(img, (235, 80), 3, (0, 0, 0), -1)         # Ojo
    
    # Gorgojo (pequeño, marrón)
    cv2.circle(img, (180, 250), 8, (0, 50, 100), -1)    # Gorgojo
    
    return img

def imagen_a_base64(img_bgr):
    """Convierte imagen BGR a base64 para envío HTTP"""
    # Convertir BGR a RGB
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    
    # Convertir a PIL
    img_pil = Image.fromarray(img_rgb)
    
    # Convertir a bytes
    buffer = io.BytesIO()
    img_pil.save(buffer, format='JPEG')
    img_bytes = buffer.getvalue()
    
    # Convertir a base64
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return img_base64

def probar_endpoint_health():
    """Prueba el endpoint de salud"""
    print("🔍 Probando endpoint /health...")
    
    try:
        response = requests.get("http://localhost:5000/health", timeout=10)
        if response.status_code == 200:
            print(f"✅ Health OK: {response.text}")
            return True
        else:
            print(f"❌ Health Error: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar al servicio")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def probar_endpoint_analyze():
    """Prueba el endpoint de análisis"""
    print("\n🔍 Probando endpoint /analyze...")
    
    # Crear imagen de prueba
    img_prueba = crear_imagen_prueba()
    img_base64 = imagen_a_base64(img_prueba)
    
    # Preparar datos para envío
    data = {
        "image": img_base64,
        "format": "base64"
    }
    
    try:
        print("📤 Enviando imagen de prueba...")
        response = requests.post(
            "http://localhost:5000/analyze",
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            resultado = response.json()
            print("✅ Análisis exitoso!")
            
            # Mostrar información clave
            print("\n📊 RESULTADOS DEL ANÁLISIS:")
            print("-" * 40)
            
            # Información básica
            if "tipo_imagen" in resultado:
                print(f"Tipo de imagen: {resultado['tipo_imagen']}")
            
            # Análisis base
            if "analisis_base" in resultado:
                analisis = resultado["analisis_base"]
                print(f"Cultivo detectado: {analisis.get('cultivo_detectado', 'No detectado')}")
                print(f"Confianza cultivo: {analisis.get('confianza_cultivo', 0):.2f}")
                print(f"Fauna detectada: {analisis.get('fauna_detectada', False)}")
                print(f"Tipo fauna: {analisis.get('tipo_fauna', 'No especificado')}")
                
                # Problemas detectados
                problemas = analisis.get('problemas_detectados', {})
                print(f"Problemas: {problemas}")
            
            # Análisis híbrido (NUEVO)
            if "analisis_hibrido" in resultado:
                hibrido = resultado["analisis_hibrido"]
                print(f"\n🤖 ANÁLISIS HÍBRIDO:")
                print(f"Métodos usados: {hibrido.get('metodos_usados', [])}")
                print(f"Cultivo detectado: {hibrido.get('cultivo_detectado', 'No detectado')}")
                print(f"Fauna detectada: {hibrido.get('fauna_detectada', False)}")
                print(f"Confianza general: {hibrido.get('confianza_general', 0):.2f}")
                
                # Resultados de Gemini
                if "gemini" in hibrido and "error" not in hibrido["gemini"]:
                    gemini = hibrido["gemini"]
                    print(f"\n🎯 GEMINI 2.0:")
                    print(f"Objetos detectados: {len(gemini.get('objetos', []))}")
                    for obj in gemini.get('objetos', [])[:3]:  # Primeros 3
                        print(f"  • {obj.get('etiqueta', 'Sin etiqueta')} (confianza: {obj.get('confianza', 0):.2f})")
                else:
                    print("\n⚠️ Gemini no disponible o con error")
            
            return True
            
        else:
            print(f"❌ Error en análisis: {response.status_code}")
            print(f"Respuesta: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar al servicio")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def probar_endpoint_analyze_form():
    """Prueba el endpoint de análisis con form-data (como Telegram)"""
    print("\n🔍 Probando endpoint /analyze con form-data...")
    
    # Crear imagen de prueba
    img_prueba = crear_imagen_prueba()
    
    # Guardar imagen temporalmente
    cv2.imwrite("test_image.jpg", img_prueba)
    
    try:
        with open("test_image.jpg", "rb") as f:
            files = {"image": ("test_image.jpg", f, "image/jpeg")}
            
            print("📤 Enviando imagen con form-data...")
            response = requests.post(
                "http://localhost:5000/analyze",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            resultado = response.json()
            print("✅ Análisis con form-data exitoso!")
            
            # Verificar si el análisis híbrido está funcionando
            if "analisis_hibrido" in resultado:
                print("🎉 ¡SISTEMA HÍBRIDO FUNCIONANDO!")
                hibrido = resultado["analisis_hibrido"]
                if hibrido.get("metodos_usados"):
                    print(f"✅ Métodos activos: {hibrido['metodos_usados']}")
                else:
                    print("⚠️ Sistema híbrido disponible pero no activo")
            else:
                print("❌ Sistema híbrido NO detectado en respuesta")
            
            return True
            
        else:
            print(f"❌ Error en análisis form-data: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        # Limpiar archivo temporal
        import os
        try:
            os.remove("test_image.jpg")
        except:
            pass

def main():
    """Función principal de pruebas"""
    print("🧪 PRUEBAS DE ENDPOINTS DEL SISTEMA HÍBRIDO")
    print("=" * 50)
    
    # Test 1: Health check
    health_ok = probar_endpoint_health()
    
    if not health_ok:
        print("\n❌ El servicio no está funcionando")
        print("📋 Ejecuta: docker compose up -d")
        return
    
    # Test 2: Análisis con JSON
    analyze_ok = probar_endpoint_analyze()
    
    # Test 3: Análisis con form-data (como Telegram)
    form_ok = probar_endpoint_analyze_form()
    
    # Resumen
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE PRUEBAS")
    print("=" * 50)
    print(f"✅ Health check: {'OK' if health_ok else 'FALLO'}")
    print(f"✅ Análisis JSON: {'OK' if analyze_ok else 'FALLO'}")
    print(f"✅ Análisis form-data: {'OK' if form_ok else 'FALLO'}")
    
    if analyze_ok and form_ok:
        print("\n🎉 ¡TODOS LOS ENDPOINTS FUNCIONANDO!")
        print("📱 Puedes usar el endpoint /analyze con form-data para Telegram")
    else:
        print("\n⚠️ Algunos endpoints tienen problemas")

if __name__ == "__main__":
    main()
