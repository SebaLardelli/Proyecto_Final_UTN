from .utils import bytes_a_cv2img
from .image_detection import detectar_tipo_imagen, detectar_fauna
from .agronomy_analysis import analizar_imagen_agro
from .grain_analysis import analizar_granos
from .hybrid_analyzer import analizar_imagen_hibrida
from .supabase_client import SupabaseClient

class IntelligentAnalyzer:
    def __init__(self):
        self.supabase = SupabaseClient()

    def _build_resumen_tecnico(self, tipo_imagen, agro_data, granos_data, fauna_info, hybrid_data):
        resumen = {
            "tipo_imagen": tipo_imagen,
            "fauna_detectada": fauna_info["fauna_detectada"],
            "fauna_area_pct": fauna_info["fauna_area_pct"],
            "fauna_labels": fauna_info["fauna_labels"],
        }

        if tipo_imagen == "cultivo_campo" and agro_data:
            resumen.update({
                "cobertura_marron_pct": agro_data["cobertura_marron_pct"],
                "estres_hidrico": agro_data["alerta_estres"],
                "manchas_foliares": len(agro_data["manchas_detectadas"]) > 0,
            })

        if tipo_imagen == "grano_muestra" and granos_data:
            resumen.update({
                "cultivo_detectado": granos_data["cultivo_detectado"],
                "confianza_cultivo": granos_data["confianza_cultivo"],
                "moho_superficial": granos_data["moho_superficial"],
                "pudricion_probable": granos_data["pudricion_probable"],
                "resumen_calidad": granos_data["resumen_calidad"],
                "fauna_labels": granos_data["fauna_labels"],
            })

        if hybrid_data:
            resumen["detalles_visuales_avanzados"] = hybrid_data.get("objetos", [])

            rb = hybrid_data.get("resumen_biologico", {})
            resumen["biologia_detectada"] = {
                "insectos_presentes": rb.get("insectos_presentes", False),
                "gusanos_presentes": rb.get("gusanos_presentes", False),
                "roedores_presentes": rb.get("roedores_presentes", False),
                "aves_presentes": rb.get("aves_presentes", False),
                "hongos_moho_presentes": rb.get("hongos_moho_presentes", False),
                "cultivos_detectados": rb.get("cultivos_detectados", [])
            }

        return resumen

    def _nivel_urgencia(self, tipo_imagen, fauna_info, granos_data, agro_data):
        # 1. Fauna sobre grano -> CRÍTICA: contaminación directa
        if fauna_info["fauna_detectada"] and tipo_imagen == "grano_muestra":
            return ("CRÍTICA",
                    "Se detectó presencia biológica directa sobre el material. "
                    "Separar inmediatamente la muestra comprometida y evitar mezclar con material sano.")

        # 2. Hongos / pudrición en grano -> ALTA
        if granos_data and (granos_data["moho_superficial"] or granos_data["pudricion_probable"]):
            return ("ALTA",
                    "Hay indicios de moho / pudrición. Aislar esa fracción y controlar humedad/temperatura.")

        # 3. Estrés hídrico / manchas foliares en cultivo -> MEDIA
        if agro_data and (agro_data["alerta_estres"] or len(agro_data["manchas_detectadas"]) > 0):
            return ("MEDIA",
                    "El cultivo muestra zonas secas o decoloración localizada. Monitorear riego y sanidad.")

        # 4. Caso base -> BAJA
        return ("BAJA",
                "No se detectan problemas severos a simple vista. Mantener monitoreo rutinario.")

    def _extra_recs_supabase(self, resumen_textual):
        # TODO: embedding real + self.supabase.match_documents
        return self.supabase.match_documents(embedding_vector=[0.0]*1536)

    def _armar_texto_final(self, tipo_imagen, agro_data, granos_data,
                           fauna_info, hybrid_data,
                           urgencia_label, urgencia_msg, recs_supabase):

        partes = []
        partes.append("DIAGNÓSTICO VISUAL:")

        # cultivo / campo
        if tipo_imagen == "cultivo_campo" and agro_data:
            partes.append(agro_data["mensaje_agronomico"])

        # granos / muestra
        if tipo_imagen == "grano_muestra" and granos_data:
            if granos_data["cultivo_detectado"] != "desconocido":
                partes.append(
                    f"Posible grano/cultivo: {granos_data['cultivo_detectado']} "
                    f"(confianza {granos_data['confianza_cultivo']})."
                )
            partes.append(granos_data["resumen_calidad"])

        # fauna clásica (opencv)
        if fauna_info["fauna_detectada"]:
            descs = ", ".join(fauna_info["fauna_labels"]) or "organismos presentes"
            partes.append(
                f"Se observa presencia biológica sobre/entre el material ({descs})."
            )

        # info de Gemini (híbrido)
        rb = hybrid_data.get("resumen_biologico", {}) if hybrid_data else {}
        bio_msgs = []
        if rb.get("insectos_presentes"):
            bio_msgs.append("Presencia de insectos sobre el grano.")
        if rb.get("gusanos_presentes"):
            bio_msgs.append("Se observan gusanos / larvas en contacto directo con el material.")
        if rb.get("roedores_presentes"):
            bio_msgs.append("Se detecta posible roedor entre el material.")
        if rb.get("aves_presentes"):
            bio_msgs.append("Se detecta posible ave alimentándose del material.")
        if rb.get("hongos_moho_presentes"):
            bio_msgs.append("Se observan zonas con posible hongo / moho superficial.")
        if rb.get("cultivos_detectados"):
            bio_msgs.append(
                "El material parece incluir: " + "; ".join(rb["cultivos_detectados"])
            )

        if bio_msgs:
            partes.append("\n".join(bio_msgs))

        # listado detallado por objeto (bbox)
        if hybrid_data and hybrid_data.get("objetos"):
            partes.append("Detalle visual detectado automáticamente:")
            for obj in hybrid_data["objetos"]:
                lbl = obj.get("label", "objeto observado")
                cat = obj.get("categoria", None)
                esp = obj.get("especie_posible", None)
                conf = obj.get("confianza", None)

                linea = f"- {lbl}"
                if cat:
                    linea += f" [{cat}]"
                if esp:
                    linea += f" ({esp})"
                if conf is not None:
                    linea += f" (confianza {conf})"
                partes.append(linea)

        partes.append("")
        partes.append("RECOMENDACIONES OPERATIVAS:")
        if recs_supabase:
            for r in recs_supabase:
                partes.append(f"- {r}")
        else:
            partes.append("- Separar material sospechoso y controlar humedad.")
            partes.append("- Restringir acceso de fauna al lote / almacenamiento.")
            partes.append("- Monitorear evolución.")

        partes.append("")
        partes.append("NIVEL DE URGENCIA:")
        partes.append(f"{urgencia_label}. {urgencia_msg}")

        return "\n".join(partes)

    def analyze_image(self, file_bytes: bytes):
        # 1. decodificar imagen
        img_bgr = bytes_a_cv2img(file_bytes)

        # 2. tipo general
        tipo_imagen = detectar_tipo_imagen(img_bgr)

        # 3. fauna clásica
        fauna_info = detectar_fauna(img_bgr)

        # 4. análisis específico según tipo
        agro_data = None
        granos_data = None
        if tipo_imagen == "cultivo_campo":
            agro_data = analizar_imagen_agro(img_bgr)
        if tipo_imagen == "grano_muestra":
            granos_data = analizar_granos(img_bgr, fauna_info)

        # 5. visión avanzada (Gemini)
        hybrid_data = analizar_imagen_hibrida(img_bgr)

        # 6. urgencia
        urgencia_label, urgencia_msg = self._nivel_urgencia(
            tipo_imagen, fauna_info, granos_data, agro_data
        )

        # 7. resumen técnico
        resumen_tecnico = self._build_resumen_tecnico(
            tipo_imagen, agro_data, granos_data, fauna_info, hybrid_data
        )

        # 8. recomendaciones históricas
        resumen_textual = f"{tipo_imagen} {resumen_tecnico}"
        recs_supabase = self._extra_recs_supabase(resumen_textual)

        # 9. texto humano final
        diagnostico_texto = self._armar_texto_final(
            tipo_imagen, agro_data, granos_data,
            fauna_info, hybrid_data,
            urgencia_label, urgencia_msg, recs_supabase
        )

        # 10. respuesta final lista para Telegram / n8n
        return {
            "ok": True,
            "diagnostico_texto": diagnostico_texto,
            "resumen_tecnico": resumen_tecnico,
            "urgencia": {
                "nivel": urgencia_label,
                "mensaje": urgencia_msg
            },
            "vision_avanzada": {
                "objetos": hybrid_data.get("objetos", []),
                "imagen_anotada_base64": hybrid_data.get("imagen_anotada_base64"),
                "ruta_archivo_local": hybrid_data.get("ruta_salida")
            }
        }
