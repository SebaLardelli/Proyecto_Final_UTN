import cv2
import numpy as np
from .config import (
    VERDE_MIN, VERDE_MAX,
    MARRON_MIN, MARRON_MAX,
    MIN_SPOT_AREA,
    UMBRAL_VERDE_CONTEXTO,
    UMBRAL_ALERTA_ESTRES_MARRON,
)
from .utils import porcentaje

def detectar_cobertura(img_bgr):
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    mask_verde  = cv2.inRange(img_hsv, VERDE_MIN,  VERDE_MAX)
    mask_marron = cv2.inRange(img_hsv, MARRON_MIN, MARRON_MAX)

    cobertura_verde_pct  = porcentaje(mask_verde)
    cobertura_marron_pct = porcentaje(mask_marron)

    return cobertura_verde_pct, cobertura_marron_pct, mask_verde, mask_marron

def detectar_manchas_en_hoja(mask_verde, mask_marron, img_shape):
    kernel = np.ones((5,5), np.uint8)
    marron_clean = cv2.morphologyEx(mask_marron, cv2.MORPH_OPEN, kernel)

    cnts, _ = cv2.findContours(
        marron_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    h, w = img_shape[:2]
    manchas = []

    for c in cnts:
        area = cv2.contourArea(c)
        if area < MIN_SPOT_AREA:
            continue

        x, y, bw, bh = cv2.boundingRect(c)

        # miramos alrededor para ver si es marrón dentro de verde (lesión foliar) :contentReference[oaicite:9]{index=9}
        x0 = max(x-10, 0); y0 = max(y-10, 0)
        x1 = min(x+bw+10, w); y1 = min(y+bh+10, h)

        patch_verde = mask_verde[y0:y1, x0:x1]
        pct_verde_cerca = float(np.mean(patch_verde > 0) * 100.0)

        if pct_verde_cerca > UMBRAL_VERDE_CONTEXTO:
            manchas.append({
                "bbox": {"x": int(x), "y": int(y), "w": int(bw), "h": int(bh)},
                "area_px": float(area),
                "contexto_vegetal_pct": pct_verde_cerca
            })

    return manchas

def armar_diagnostico(cobertura_verde_pct, cobertura_marron_pct, manchas):
    alerta_estres = (
        cobertura_marron_pct > UMBRAL_ALERTA_ESTRES_MARRON
        or len(manchas) > 0
    )

    if len(manchas) > 0:
        msg = "Posible estrés hídrico / lesión foliar localizada"
    else:
        if cobertura_marron_pct > UMBRAL_ALERTA_ESTRES_MARRON:
            msg = "Alta proporción de zona seca / suelo expuesto"
        else:
            msg = "Vegetación mayormente sana"

    return alerta_estres, msg

def analizar_imagen_agro(img_bgr):
    h, w = img_bgr.shape[:2]

    cobertura_verde_pct, cobertura_marron_pct, mask_verde, mask_marron = detectar_cobertura(img_bgr)

    manchas = detectar_manchas_en_hoja(
        mask_verde=mask_verde,
        mask_marron=mask_marron,
        img_shape=img_bgr.shape
    )

    alerta_estres, mensaje = armar_diagnostico(
        cobertura_verde_pct,
        cobertura_marron_pct,
        manchas
    )

    return {
        "width_px":  w,
        "height_px": h,
        "cobertura_verde_pct":  cobertura_verde_pct,
        "cobertura_marron_pct": cobertura_marron_pct,
        "manchas_detectadas":   manchas,
        "alerta_estres":        alerta_estres,
        "mensaje_agronomico":   mensaje
    }