#!/usr/bin/env python3
"""
Serveur local pour le Projet Français - Analyseur d'Émotions IA
Lance avec : python serveur.py
Puis ouvre : http://localhost:8000
"""

import http.server
import json
import urllib.request
import urllib.error
import os
import time
import random
import socket

# ============================================================
#  La clé API est saisie depuis la page web (pas besoin
#  de modifier ce fichier)
# ============================================================
API_KEY = ""
# ============================================================

PORT = 8000
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def get_env_int(name, default):
    try:
        return int(os.getenv(name, str(default)))
    except Exception:
        return default


def get_env_float(name, default):
    try:
        return float(os.getenv(name, str(default)))
    except Exception:
        return default


CONFIG = {
    "api_timeout_seconds": get_env_float("API_TIMEOUT_SECONDS", 45.0),
    "api_max_retries": get_env_int("API_MAX_RETRIES", 4),
    "api_retry_base_delay": get_env_float("API_RETRY_BASE_DELAY", 1.0),
    "api_retry_max_delay": get_env_float("API_RETRY_MAX_DELAY", 20.0),
    "summary_max_input_words": get_env_int("SUMMARY_MAX_INPUT_WORDS", 3000),
    "openrouter_model": os.getenv("OPENROUTER_MODEL", "openrouter/auto"),
    "openrouter_referrer": os.getenv("OPENROUTER_REFERRER", "http://localhost:8000"),
    "openrouter_title": os.getenv("OPENROUTER_TITLE", "Analyseur d'Emotions IA"),
}


class Handler(http.server.SimpleHTTPRequestHandler):

    def _retry_delay(self, attempt, retry_after=None):
        if retry_after is not None:
            return min(max(retry_after, 0.0), CONFIG["api_retry_max_delay"])

        exp = CONFIG["api_retry_base_delay"] * (2 ** max(attempt - 1, 0))
        jitter = random.uniform(0.0, 0.35)
        return min(exp + jitter, CONFIG["api_retry_max_delay"])

    def _read_retry_after(self, err):
        try:
            header_val = err.headers.get("Retry-After") if err.headers else None
            if not header_val:
                return None
            return float(header_val)
        except Exception:
            return None

    def _is_retriable_http(self, code):
        return code in {408, 409, 425, 429, 500, 502, 503, 504}

    def _request_json_with_retry(self, url, payload, headers):
        data = json.dumps(payload).encode("utf-8")
        last_error = None

        for attempt in range(1, CONFIG["api_max_retries"] + 1):
            try:
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers=headers,
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=CONFIG["api_timeout_seconds"]) as resp:
                    return json.loads(resp.read())

            except urllib.error.HTTPError as e:
                last_error = e
                if not self._is_retriable_http(e.code) or attempt >= CONFIG["api_max_retries"]:
                    raise
                delay = self._retry_delay(attempt, self._read_retry_after(e))
                print(f"  Retry HTTP {e.code} in {delay:.1f}s (attempt {attempt}/{CONFIG['api_max_retries']})")
                time.sleep(delay)

            except (urllib.error.URLError, TimeoutError, socket.timeout) as e:
                last_error = e
                if attempt >= CONFIG["api_max_retries"]:
                    raise
                delay = self._retry_delay(attempt)
                print(f"  Retry network error in {delay:.1f}s (attempt {attempt}/{CONFIG['api_max_retries']})")
                time.sleep(delay)

        if last_error:
            raise last_error

    def log_message(self, format, *args):
        print(f"  [{self.address_string()}] {format % args}")

    def do_OPTIONS(self):
        """Répondre aux pré-requêtes CORS"""
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_POST(self):
        """Gérer les routes API"""
        if self.path == "/api/resume":
            self._handle_resume()
        elif self.path == "/api/setkey":
            self._handle_setkey()
        else:
            self._json_response(404, {"error": "Route inconnue"})

    def do_GET(self):
        """Servir les fichiers statiques (page HTML)"""
        if self.path == "/" or self.path == "":
            # Supporte le nom de fichier local "index (1).html"
            if os.path.exists("index.html"):
                self.path = "/index.html"
            else:
                self.path = "/index (1).html"
        elif self.path == "/api/health":
            self._json_response(200, {"ok": True, "port": PORT})
            return
        super().do_GET()

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _handle_setkey(self):
        global API_KEY
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body)
            key = data.get("key", "").strip()
            key = "".join(c for c in key if 32 <= ord(c) <= 126)

            if not key.startswith("sk-or-v1-"):
                self._json_response(
                    400,
                    {"error": "Clé invalide — format attendu: sk-or-v1-... (OpenRouter)"},
                )
                return

            API_KEY = key
            print(f"  Cle API configuree (openrouter): {API_KEY[:14]}...")
            self._json_response(200, {"ok": True, "provider": "openrouter"})
        except Exception as e:
            self._json_response(500, {"error": str(e)})

    def _call_openrouter_resume(self, texte):
        prompt = (
            "Tu es un assistant specialise en litterature francaise. "
            "Genere un resume clair, precis et fidele au texte original. "
            "Le resume doit etre redige a la 3eme personne, en prose continue, "
            "et faire environ 120 a 180 mots. "
            "Reponds uniquement avec le texte du resume.\n\n"
            f"Texte:\n{texte}"
        )

        payload = {
            "model": CONFIG["openrouter_model"],
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": 0.2,
            "max_tokens": 700,
        }

        result = self._request_json_with_retry(
            OPENROUTER_URL,
            payload,
            {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {API_KEY}",
                "HTTP-Referer": CONFIG["openrouter_referrer"],
                "X-Title": CONFIG["openrouter_title"],
            },
        )
        choices = result.get("choices") or []
        if not choices:
            raise RuntimeError("Aucun candidat renvoye par OpenRouter")

        message = choices[0].get("message") or {}
        content = message.get("content")
        if isinstance(content, list):
            resume = "\n".join(
                (part.get("text") or "").strip()
                for part in content
                if isinstance(part, dict) and part.get("text")
            ).strip()
        else:
            resume = (content or "").strip()

        if len(resume) < 30:
            raise RuntimeError("Reponse OpenRouter vide ou trop courte")
        return resume

    def _handle_resume(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body)
            texte = data.get("texte", "")

            if len(texte.strip()) < 30:
                self._json_response(400, {"error": "Texte trop court"})
                return

            mots = texte.split()
            texte_tronque = " ".join(mots[:CONFIG["summary_max_input_words"]])

            if not API_KEY.startswith("sk-or-v1-"):
                self._json_response(401, {"error": "Clé OpenRouter non configurée. Entre une clé sk-or-v1-..."})
                return

            resume = self._call_openrouter_resume(texte_tronque)
            self._json_response(200, {"resume": resume, "mode": "openrouter"})
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            print(f"  Erreur HTTP externe {e.code}: {err_body}")
            upstream_message = None
            try:
                parsed = json.loads(err_body)
                if isinstance(parsed, dict):
                    error_obj = parsed.get("error")
                    if isinstance(error_obj, dict):
                        upstream_message = error_obj.get("message")
                    elif isinstance(error_obj, str):
                        upstream_message = error_obj
            except Exception:
                upstream_message = None

            final_msg = (
                f"OpenRouter error {e.code}: {upstream_message}"
                if upstream_message
                else f"OpenRouter error {e.code}."
            )
            self._json_response(
                502,
                {
                    "error": final_msg
                },
            )
        except Exception as e:
            print(f"  Erreur serveur: {e}")
            self._json_response(
                502,
                {"error": "Erreur serveur pendant l'appel OpenRouter. Verifie la clé sk-or-v1- et reessaie."},
            )

    def _json_response(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("  Entre ta cle API OpenRouter sur la page web (sk-or-v1-...).")

    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 55)
    print("  Serveur Projet Français demarre !")
    print(f"  Ouvre dans ton navigateur : http://localhost:{PORT}")
    print("  Arrete avec Ctrl+C")
    print("=" * 55)

    server = http.server.HTTPServer(("localhost", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Serveur arrete.")
