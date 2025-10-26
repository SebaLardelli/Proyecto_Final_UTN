import cv2
import numpy as np
import os
from datetime import datetime
from .config import (
    ANIMAL_OSCURO_MIN, ANIMAL_OSCURO_MAX,
    ANIMAL_INTERMEDIO_MIN, ANIMAL_INTERMEDIO_MAX,
    ANIMAL_BRILLANTE_MIN, ANIMAL_BRILLANTE_MAX,
    MIN_ANIMAL_AREA, MAX_ANIMAL_AREA,
)
from .utils import porcentaje

def detectar_fauna(img_bgr):
    """
    Detecta fauna visible (insectos, gusanos/larvas, aves, roedores / animales)
    Devuelve un resumen compacto para el resto del pipeline.
    """
    h, w = img_bgr.shape[:2]
    total_pixels = h * w

    # Carpeta de debug para inspeccionar después (esto te ayuda en campo)
    output_dir = "/app/output"
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    debug_original = os.path.join(output_dir, f"fauna_debug_{timestamp}.jpg")
    cv2.imwrite(debug_original, img_bgr)

    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # Rangos amplios que suelen capturar bicho / ave / animal
    mask_animales_base = cv2.inRange(hsv, ANIMAL_OSCURO_MIN, ANIMAL_OSCURO_MAX)
    mask_animales_mid  = cv2.inRange(hsv, ANIMAL_INTERMEDIO_MIN, ANIMAL_INTERMEDIO_MAX)
    mask_animales_bri  = cv2.inRange(hsv, ANIMAL_BRILLANTE_MIN, ANIMAL_BRILLANTE_MAX)

    mask_fauna = cv2.bitwise_or(mask_animales_base, mask_animales_mid)
    mask_fauna = cv2.bitwise_or(mask_fauna, mask_animales_bri)

    # Bordes para contornos (formas orgánicas)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(blurred, 50, 150)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)

    cnts, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    fauna_labels = set()
    area_total_fauna = 0
    detecciones_contadas = 0

    for c in cnts:
        area = cv2.contourArea(c)
        if area < MIN_ANIMAL_AREA or area > MAX_ANIMAL_AREA:
            continue

        x, y, bw, bh = cv2.boundingRect(c)
        aspect_ratio = bw / bh if bh > 0 else 1.0

        # Heurística básica:
        # - cosas muy chicas y alargadas -> insecto / gusano
        # - medianas con forma suave -> ave
        # - grandes alargadas -> roedor / animal
        if area < 1500:
            fauna_labels.add("insecto/gusano")
        elif area < 8000:
            fauna_labels.add("ave")
        else:
            fauna_labels.add("roedor/animal")

        area_total_fauna += area
        detecciones_contadas += 1

    hay_fauna = detecciones_contadas > 0
    fauna_area_pct = (area_total_fauna / float(total_pixels)) * 100.0 if total_pixels > 0 else 0.0

    return {
        "fauna_detectada": hay_fauna,
        "fauna_area_pct": fauna_area_pct,
        "fauna_labels": list(fauna_labels),
        "debug_guardado": debug_original
    }


def detectar_tipo_imagen(img_bgr):
    """
    Decide si la imagen es más tipo 'grano_muestra' (granos en mesa / silo / bolsa)
    o 'cultivo_campo' (planta / lote), o una mezcla con fauna.
    Lógica inspirada en tu versión larga. :contentReference[oaicite:7]{index=7}
    """
    h, w = img_bgr.shape[:2]
    total_pixels = h * w

    fauna_info = detectar_fauna(img_bgr)

    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # Verde (campo / cultivo)
    verde_min = np.array([35, 50, 50])
    verde_max = np.array([85, 255, 255])

    # Amarillo/beige (grano)
    grano_min = np.array([15, 120, 120])
    grano_max = np.array([35, 255, 255])

    mask_verde = cv2.inRange(hsv, verde_min, verde_max)
    mask_grano = cv2.inRange(hsv, grano_min, grano_max)

    pct_verde = (np.sum(mask_verde > 0) / total_pixels) * 100.0
    pct_grano = (np.sum(mask_grano > 0) / total_pixels) * 100.0

    # círculos ~ granos vistos cerca
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=20,
        param1=50,
        param2=25,
        minRadius=5,
        maxRadius=80
    )
    num_circulos = 0 if circles is None else len(circles[0])

    # si hay fauna y se ven granos => grano con contaminación biológica
    if fauna_info["fauna_detectada"] and (pct_grano > 3 or num_circulos > 1):
        return "grano_muestra"

    # si hay verde alto => cultivo
    if pct_verde > 12:
        return "cultivo_campo"

    # si hay color de grano o círculos -> grano
    if pct_grano > 5 or num_circulos > 2:
        return "grano_muestra"

    # fallback
    return "grano_muestra"
