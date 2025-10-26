import io
import base64
import os
import re
from typing import Dict, Any, List

import cv2
import numpy as np
from PIL import Image
import google.generativeai as genai

# 1. Configurar clave de Gemini desde variable de entorno
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("⚠️ GOOGLE_API_KEY no está seteada. El análisis híbrido no va a usar Gemini.")


def _cv2_to_pil(img_bgr: np.ndarray) -> Image.Image:
    """Convierte imagen cv2 BGR → PIL RGB."""
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img_rgb)


def _pil_to_jpeg_bytes(pil_img: Image.Image) -> bytes:
    """Convierte PIL → bytes JPEG."""
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def _best_effort_parse_jsonish(raw_txt: str) -> Dict[str, Any]:
    """
    Intenta raspar campos clave desde el texto que devuelve Gemini.
    No explota si no encuentra nada. Devuelve dict parcial.
    """
    fields = [
        "cultivo_posible",
        "fauna_detectada",
        "detalle_fauna",
        "moho_detectado",
        "riesgo_calidad",
        "riesgo_inocuidad",
    ]

    parsed: Dict[str, Any] = {}
    for key in fields:
        # Busca cosas tipo:  "clave": "valor"
        m = re.search(
            rf'"{key}"\s*:\s*"([^"]+)"',
            raw_txt,
            flags=re.IGNORECASE,
        )
        if m:
            parsed[key] = m.group(1)
        else:
            parsed[key] = None

    return parsed


def analizar_imagen_hibrida(img_bgr: np.ndarray) -> Dict[str, Any]:
    """
    Llama a Gemini (si hay API key) para que describa:
    - qué cultivo podría ser (maíz, soja, trigo, etc)
    - si se ven insectos/larvas/roedores/hongos/moho
    - riesgos de calidad e inocuidad

    Devuelve SIEMPRE un dict seguro, aunque Gemini falle.
    """

    # Respuesta por defecto si no podemos usar visión avanzada
    fallback: Dict[str, Any] = {
        "descripcion": "No se pudo generar descripción avanzada.",
        "cultivo_posible": None,
        "fauna_detectada": None,
        "detalle_fauna": None,
        "moho_detectado": None,
        "riesgo_calidad": None,
        "riesgo_inocuidad": None,
        "raw_model_output": None,
    }

    # Si no tenemos clave, devolvemos fallback y listo
    if not GEMINI_API_KEY:
        return fallback

    try:
        # 1. Pasamos la imagen a bytes JPEG
        pil_img = _cv2_to_pil(img_bgr)
        img_bytes = _pil_to_jpeg_bytes(pil_img)

        # 2. Prompt claro y estructurado
        prompt = (
            "Analiza esta imagen relacionada al agro / postcosecha / almacenamiento de granos.\n\n"
            "Responde en formato JSON con EXACTAMENTE estas claves:\n"
            "cultivo_posible: (ej. 'maíz', 'soja', 'trigo', 'sorgo', o 'indeterminado')\n"
            "fauna_detectada: lista breve (por ejemplo 'gorgojos', 'larvas', 'roedores', 'aves', 'ninguna evidente')\n"
            "detalle_fauna: más detalle si se ve plaga, roedor, insecto, hongo, etc\n"
            "moho_detectado: describe si ves moho/hongo/colonias blanquecinas/verdosas/negro verdosas\n"
            "riesgo_calidad: riesgo para calidad del grano (ej calentamiento, humedad, podredumbre)\n"
            "riesgo_inocuidad: si hay algo que pueda contaminar alimento o mercadería\n\n"
            "IMPORTANTE:\n"
            "- Si NO estás seguro de algo, decí 'indeterminado', no inventes.\n"
            "- No afirmes especies exactas si la calidad de imagen no es suficiente.\n"
        )

        # 3. Llamamos Gemini
        model = genai.GenerativeModel("gemini-2.5-flash")

        response = model.generate_content([
            {"text": prompt},
            {
                "inline_data": {
                    "mime_type": "image/jpeg",
                    "data": base64.b64encode(img_bytes).decode("utf-8"),
                }
            },
        ])

        # 4. Obtenemos el texto crudo
        raw_txt = response.text if hasattr(response, "text") else str(response)

        # 5. Intento de parseo
        parsed = _best_effort_parse_jsonish(raw_txt)
        parsed["raw_model_output"] = raw_txt

        # 6. Generar una descripción amigable, tipo resumen humano
        desc_lines: List[str] = []

        if parsed.get("cultivo_posible"):
            desc_lines.append(f"Cultivo posible: {parsed['cultivo_posible']}")

        if parsed.get("fauna_detectada") or parsed.get("detalle_fauna"):
            fauna_main = parsed.get("fauna_detectada") or "sin fauna clara"
            fauna_det = parsed.get("detalle_fauna")
            if fauna_det:
                desc_lines.append(f"Fauna/plaga: {fauna_main} ({fauna_det})")
            else:
                desc_lines.append(f"Fauna/plaga: {fauna_main}")

        if parsed.get("moho_detectado"):
            desc_lines.append(f"Moho/Hongo: {parsed['moho_detectado']}")

        if parsed.get("riesgo_calidad"):
            desc_lines.append(f"Riesgo calidad: {parsed['riesgo_calidad']}")

        if parsed.get("riesgo_inocuidad"):
            desc_lines.append(f"Riesgo inocuidad: {parsed['riesgo_inocuidad']}")

        if desc_lines:
            descripcion_final = "\n".join(desc_lines)
        else:
            descripcion_final = (
                "Análisis avanzado generado, pero no se pudo extraer información clara."
            )

        # 7. Adjuntar la descripción en la salida
        parsed["descripcion"] = descripcion_final

        return parsed

    except Exception as e:
        print(f"⚠️ Error en analizar_imagen_hibrida (Gemini): {e}")
        return fallback
