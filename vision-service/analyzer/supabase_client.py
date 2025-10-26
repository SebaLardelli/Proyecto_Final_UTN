import os
import requests
from typing import List, Dict, Any, Optional

class SupabaseClient:
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.service_key = os.getenv("SUPABASE_SERVICE_KEY", os.getenv("SUPABASE_ANON_KEY", ""))
        if not self.url or not self.service_key:
            # Si falta, no rompemos el contenedor. Podemos ser más suaves:
            print("⚠️ Falta SUPABASE_URL o SUPABASE_SERVICE_KEY en las variables de entorno")
            self.url = ""
            self.service_key = ""
        self.headers = {
            "apikey": self.service_key,
            "Authorization": f"Bearer {self.service_key}",
            "Content-Type": "application/json"
        }

    def match_documents(self, embedding_vector, match_count: int = 3, filter_metadata: Dict[str, Any] = {}):
        """
        Busca textos similares en Supabase vía función match_documents.
        Si no hay credenciales, devolvemos [].
        """
        if not self.url or not self.service_key:
            return []
        try:
            rpc_url = f"{self.url}/rest/v1/rpc/match_documents"
            payload = {
                "query_embedding": embedding_vector,
                "match_count": match_count,
                "filter": filter_metadata
            }
            resp = requests.post(rpc_url, json=payload, headers=self.headers, timeout=20)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"Error Supabase match_documents: {e}")
            return []
