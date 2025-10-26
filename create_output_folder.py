#!/usr/bin/env python3
"""
Script para crear carpeta output y guardar imágenes analizadas
"""
import os
import cv2
import numpy as np
from datetime import datetime

def create_output_folder():
    """Crear carpeta output si no existe"""
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✅ Carpeta '{output_dir}' creada")
    return output_dir

def save_debug_image(img_bgr, filename_prefix="debug"):
    """Guardar imagen con información de debug"""
    output_dir = create_output_folder()
    
    # Generar nombre único
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.jpg"
    filepath = os.path.join(output_dir, filename)
    
    # Guardar imagen
    cv2.imwrite(filepath, img_bgr)
    print(f"✅ Imagen guardada: {filepath}")
    
    return filepath

if __name__ == "__main__":
    # Crear carpeta output
    create_output_folder()
    print("📁 Carpeta output lista para guardar imágenes de debug")
