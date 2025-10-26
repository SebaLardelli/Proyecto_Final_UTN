import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv

from analyzer.intelligent_analyzer import IntelligentAnalyzer
# si usás logging de python:
# import logging; logging.basicConfig(level=logging.INFO)

# 1) leer variables del .env
load_dotenv()

app = Flask(__name__)

# 2) iniciar el analizador (manejo de error para no caer en 500)
try:
    core = IntelligentAnalyzer()
    print("✅ Analyzer listo")
except Exception as e:
    core = None
    print(f"⚠️ Error inicializando Analyzer: {e}")


@app.route("/health", methods=["GET"])
def health():
    """Chequeo simple desde n8n: GET http://analyzer:5000/health"""
    if core is None:
        return jsonify({"status": "degraded", "error": "Analyzer no inicializado"}), 500
    return jsonify({"status": "ok"}), 200


def _run_analysis_from_request(req):
    """
    Lógica compartida entre /analizar (nuevo) y /analyze (alias legacy).
    Espera multipart/form-data con campo 'image' (binario).
    """
    if core is None:
        return jsonify({"ok": False, "error": "Analyzer no inicializado"}), 500

    if "image" not in req.files:
        return jsonify({
            "ok": False,
            "error": "Falta campo 'image'. Enviá la imagen como form-data con la key 'image'."
        }), 400

    file_bytes = req.files["image"].read()

    # El analizador devuelve siempre un dict JSONable
    result = core.analyze_image(file_bytes)
    return jsonify(result), 200


# ✅ RUTA NUEVA (en español)
@app.route("/analizar", methods=["POST"])
def analizar_es():
    return _run_analysis_from_request(request)


# ✅ ALIAS LEGACY (si tu nodo de n8n ya apuntaba a /analyze)
@app.route("/analyze", methods=["POST"])
def analizar_alias_ingles():
    return _run_analysis_from_request(request)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

