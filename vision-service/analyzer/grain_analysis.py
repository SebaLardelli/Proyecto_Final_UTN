import cv2
import numpy as np
from .config import (
    GRANO_SANO_MIN, GRANO_SANO_MAX,
    HONGO_NEGRO_MIN, HONGO_NEGRO_MAX,
    MOHO_VERDE_MIN, MOHO_VERDE_MAX,
    PUDRICION_MIN, PUDRICION_MAX,
    HONGO_BLANCO_MIN, HONGO_BLANCO_MAX,
    HONGO_AMARILLO_MIN, HONGO_AMARILLO_MAX,
    INSECTOS_MIN, INSECTOS_MAX,
    MANCHAS_ROJAS_MIN, MANCHAS_ROJAS_MAX,
    MANCHAS_AZULES_MIN, MANCHAS_AZULES_MAX,
    MIN_GRAIN_AREA, MAX_GRAIN_AREA,
    UMBRAL_MANCHA_LEVE, UMBRAL_MANCHA_MODERADA,
    MAIZ_MIN, MAIZ_MAX,
    TRIGO_MIN, TRIGO_MAX,
    SOJA_MIN, SOJA_MAX,
    GIRASOL_MIN, GIRASOL_MAX,
)
from .utils import porcentaje

def detectar_granos_individuales(img_bgr):
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    hsv  = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    # máscara por color de grano sano
    mask_granos = cv2.inRange(hsv, GRANO_SANO_MIN, GRANO_SANO_MAX)

    # threshold adaptativo para bordes de granos
    blurred = cv2.GaussianBlur(gray, (3,3), 0)
    thresh_adapt = cv2.adaptiveThreshold(
        blurred, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11, 2
    )

    granos = []

    # contornos por color
    cnts_c, _ = cv2.findContours(mask_granos, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts_c:
        area = cv2.contourArea(c)
        if MIN_GRAIN_AREA < area < MAX_GRAIN_AREA:
            x,y,w,h = cv2.boundingRect(c)
            granos.append({
                "area": float(area),
                "bbox": {"x":int(x),"y":int(y),"w":int(w),"h":int(h)},
                "metodo":"color"
            })

    # contornos por adaptativo (para sumar granos que no entraron por color)
    cnts_a, _ = cv2.findContours(thresh_adapt, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts_a:
        area = cv2.contourArea(c)
        if MIN_GRAIN_AREA < area < MAX_GRAIN_AREA:
            x,y,w,h = cv2.boundingRect(c)
            # evitar duplicado (distancia cercana)
            dup = False
            for g in granos:
                dx = g["bbox"]["x"] - x
                dy = g["bbox"]["y"] - y
                if (dx*dx+dy*dy)**0.5 < 20:
                    dup = True
                    break
            if not dup:
                granos.append({
                    "area": float(area),
                    "bbox": {"x":int(x),"y":int(y),"w":int(w),"h":int(h)},
                    "metodo":"adaptativo"
                })

    return granos

def analizar_color_grano(img_bgr, bbox):
    """
    Devuelve severidad ('sano','leve','moderado','severo'),
    problema principal ('moho_verde','pudricion','hongo_negro', etc),
    y % afectado.
    """
    x,y,w,h = bbox["x"], bbox["y"], bbox["w"], bbox["h"]
    roi = img_bgr[y:y+h, x:x+w]
    if roi.size == 0:
        return "desconocido","desconocido",0.0

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    mask_hongo_negro = cv2.inRange(hsv, HONGO_NEGRO_MIN, HONGO_NEGRO_MAX)
    mask_moho_verde  = cv2.inRange(hsv, MOHO_VERDE_MIN,  MOHO_VERDE_MAX)
    mask_pudricion   = cv2.inRange(hsv, PUDRICION_MIN,   PUDRICION_MAX)
    mask_blanco      = cv2.inRange(hsv, HONGO_BLANCO_MIN,HONGO_BLANCO_MAX)
    mask_amarillo    = cv2.inRange(hsv, HONGO_AMARILLO_MIN,HONGO_AMARILLO_MAX)
    mask_insecto     = cv2.inRange(hsv, INSECTOS_MIN,    INSECTOS_MAX)
    mask_roja        = cv2.inRange(hsv, MANCHAS_ROJAS_MIN,MANCHAS_ROJAS_MAX)
    mask_azul        = cv2.inRange(hsv, MANCHAS_AZULES_MIN,MANCHAS_AZULES_MAX)
    mask_sano        = cv2.inRange(hsv, GRANO_SANO_MIN,  GRANO_SANO_MAX)

    porcentajes = {
        "hongo_negro": porcentaje(mask_hongo_negro),
        "moho_verde":  porcentaje(mask_moho_verde),
        "pudricion":   porcentaje(mask_pudricion),
        "hongo_blanco":porcentaje(mask_blanco),
        "hongo_amarillo":porcentaje(mask_amarillo),
        "insectos":    porcentaje(mask_insecto),
        "manchas_rojas": porcentaje(mask_roja),
        "manchas_azules": porcentaje(mask_azul),
        "sano":        porcentaje(mask_sano),
    }

    problema_principal = max(porcentajes, key=porcentajes.get)
    pct_afectado = porcentajes[problema_principal]

    # severidad según % de área afectada (tu lógica de leve/moderado/severo) :contentReference[oaicite:12]{index=12}
    if problema_principal == "sano" or pct_afectado < UMBRAL_MANCHA_LEVE:
        severidad = "sano"
    elif pct_afectado < UMBRAL_MANCHA_MODERADA:
        severidad = "leve"
    elif pct_afectado < 50.0:
        severidad = "moderado"
    else:
        severidad = "severo"

    return severidad, problema_principal, pct_afectado

def detectar_cultivo(img_bgr):
    """
    Intenta adivinar el cultivo base (maíz, soja, trigo, girasol, etc.)
    según color, tamaño promedio y forma de granos. :contentReference[oaicite:13]{index=13}
    """
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, w = img_bgr.shape[:2]

    # máscaras por color
    mask_maiz    = cv2.inRange(hsv, MAIZ_MIN, MAIZ_MAX)
    mask_trigo   = cv2.inRange(hsv, TRIGO_MIN, TRIGO_MAX)
    mask_soja    = cv2.inRange(hsv, SOJA_MIN, SOJA_MAX)
    mask_girasol = cv2.inRange(hsv, GIRASOL_MIN, GIRASOL_MAX)

    pct_maiz    = porcentaje(mask_maiz)
    pct_trigo   = porcentaje(mask_trigo)
    pct_soja    = porcentaje(mask_soja)
    pct_girasol = porcentaje(mask_girasol)

    # tamaño aproximado de granos
    granos = detectar_granos_individuales(img_bgr)
    tamanos = [g["area"] for g in granos]
    tam_prom = float(np.mean(tamanos)) if tamanos else 0.0

    # heurística de score (simplificada de tu versión extendida) :contentReference[oaicite:14]{index=14}
    scores = {
        "maiz":    pct_maiz,
        "trigo":   pct_trigo,
        "soja":    pct_soja,
        "girasol": pct_girasol,
        # podés agregar sorgo/cebada/etc. si querés después
    }

    # bonus por tamaño (maíz y girasol tienden a granos grandes)
    if tam_prom > 800:
        scores["maiz"]    += 3
        scores["girasol"] += 3
    elif tam_prom > 400:
        scores["trigo"]   += 2
    elif tam_prom > 200:
        scores["soja"]    += 2

    cultivo_detectado = max(scores, key=scores.get)
    puntaje = scores[cultivo_detectado]
    confianza = min(puntaje / 25.0, 0.95)
    if confianza < 0.15:
        cultivo_detectado = "desconocido"
        confianza = 0.1

    return cultivo_detectado, confianza

def analizar_granos(img_bgr, fauna_info):
    """
    Hace el resumen de lote de granos:
    - qué cultivo parece
    - si hay moho/hongo/pudrición
    - estado general
    - si hay bicho encima
    """
    h, w = img_bgr.shape[:2]

    cultivo_detectado, confianza_cultivo = detectar_cultivo(img_bgr)

    granos = detectar_granos_individuales(img_bgr)
    total_granos = len(granos)

    granos_sanos = 0
    moho_verde_count = 0
    pudricion_count = 0
    hongo_superficial_count = 0

    for g in granos:
        sev, problema, pct = analizar_color_grano(img_bgr, g["bbox"])
        if sev == "sano":
            granos_sanos += 1
        if problema == "moho_verde":
            moho_verde_count += 1
        if problema == "pudricion":
            pudricion_count += 1
        if problema in ["hongo_negro", "hongo_blanco", "hongo_amarillo", "moho_verde"]:
            hongo_superficial_count += 1

    porcentaje_sanos = (granos_sanos / total_granos * 100.0) if total_granos > 0 else 0.0

    # calidad global tipo BUENA / REGULAR / CRÍTICA
    if porcentaje_sanos >= 90:
        calidad = "EXCELENTE"
    elif porcentaje_sanos >= 75:
        calidad = "BUENA"
    elif porcentaje_sanos >= 50:
        calidad = "REGULAR"
    else:
        calidad = "MALA"

    moho_superficial = hongo_superficial_count > 0
    pudricion_probable = pudricion_count > 0

    # Mensaje corto tipo "Mucho moho verde" / "Grano bastante sano" :contentReference[oaicite:15]{index=15}
    if total_granos == 0:
        resumen_calidad = "No se detectaron granos claros en la imagen."
    elif calidad in ["EXCELENTE", "BUENA"] and not moho_superficial and not pudricion_probable:
        resumen_calidad = "El material parece en buen estado general."
    else:
        alertas_locales = []
        if moho_superficial:
            alertas_locales.append("moho/hongo superficial")
        if pudricion_probable:
            alertas_locales.append("signos de pudrición")
        if fauna_info["fauna_detectada"]:
            alertas_locales.append("presencia de fauna directamente sobre el grano")

        if alertas_locales:
            resumen_calidad = "Problemas detectados: " + ", ".join(alertas_locales)
        else:
            resumen_calidad = "Material con varias imperfecciones visibles."

    # fauna_labels lo usamos para texto humano
    fauna_labels = fauna_info["fauna_labels"] if fauna_info["fauna_detectada"] else []

    return {
        "width_px": w,
        "height_px": h,
        "cultivo_detectado": cultivo_detectado,
        "confianza_cultivo": round(confianza_cultivo, 2),
        "moho_superficial": moho_superficial,
        "pudricion_probable": pudricion_probable,
        "resumen_calidad": resumen_calidad,
        "fauna_labels": fauna_labels,
    }
