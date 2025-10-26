import os
import numpy as np

# --- claves / API externas ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Rangos HSV para vegetación (campo) :contentReference[oaicite:1]{index=1}
VERDE_MIN = np.array([35, 40, 40])
VERDE_MAX = np.array([90, 255, 255])

MARRON_MIN = np.array([10, 40, 40])
MARRON_MAX = np.array([30, 255, 255])

MIN_SPOT_AREA = 200
UMBRAL_VERDE_CONTEXTO = 20.0        # %
UMBRAL_ALERTA_ESTRES_MARRON = 30.0  # %

# Rangos HSV para granos sanos y problemas en granos (hongos / moho / pudrición) :contentReference[oaicite:2]{index=2}
GRANO_SANO_MIN = np.array([20, 100, 100])
GRANO_SANO_MAX = np.array([30, 255, 255])

HONGO_NEGRO_MIN = np.array([0, 0, 0])
HONGO_NEGRO_MAX = np.array([180, 50, 50])

MOHO_VERDE_MIN = np.array([35, 50, 30])
MOHO_VERDE_MAX = np.array([85, 255, 150])

PUDRICION_MIN = np.array([5, 50, 30])
PUDRICION_MAX = np.array([20, 255, 120])

HONGO_BLANCO_MIN = np.array([0, 0, 200])
HONGO_BLANCO_MAX = np.array([180, 30, 255])

HONGO_AMARILLO_MIN = np.array([15, 100, 100])
HONGO_AMARILLO_MAX = np.array([35, 255, 255])

INSECTOS_MIN = np.array([0, 0, 0])
INSECTOS_MAX = np.array([180, 255, 100])

MANCHAS_ROJAS_MIN = np.array([0, 100, 50])
MANCHAS_ROJAS_MAX = np.array([10, 255, 255])

MANCHAS_AZULES_MIN = np.array([100, 100, 50])
MANCHAS_AZULES_MAX = np.array([130, 255, 255])

MIN_GRAIN_AREA = 100
MAX_GRAIN_AREA = 50000
UMBRAL_MANCHA_LEVE = 10.0
UMBRAL_MANCHA_MODERADA = 30.0

# Rangos para identificar cultivos por color dominante (maíz/soja/trigo/girasol/etc.) :contentReference[oaicite:3]{index=3}
MAIZ_MIN = np.array([10, 80, 80])
MAIZ_MAX = np.array([40, 255, 255])

TRIGO_MIN = np.array([15, 40, 80])
TRIGO_MAX = np.array([45, 255, 255])

SOJA_MIN = np.array([20, 40, 40])
SOJA_MAX = np.array([50, 255, 220])

GIRASOL_MIN = np.array([5, 40, 20])
GIRASOL_MAX = np.array([30, 255, 180])

# Rangos para fauna (roedor / ave / insecto, etc.) usados en image_detection.py :contentReference[oaicite:4]{index=4}
ANIMAL_OSCURO_MIN = np.array([0, 0, 30])
ANIMAL_OSCURO_MAX = np.array([180, 255, 150])

ANIMAL_INTERMEDIO_MIN = np.array([10, 20, 50])
ANIMAL_INTERMEDIO_MAX = np.array([40, 255, 200])

ANIMAL_BRILLANTE_MIN = np.array([0, 30, 100])
ANIMAL_BRILLANTE_MAX = np.array([180, 255, 255])

MIN_ANIMAL_AREA = 300
MAX_ANIMAL_AREA = 100000
UMBRAL_DETECCION_ANIMALES = 3.0
UMBRAL_COMPLEJIDAD_FORMA = 0.3
