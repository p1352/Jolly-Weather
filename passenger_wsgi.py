# -*- coding: utf-8 -*-
# passenger_wsgi.py
# Point d'entrée pour l'hébergement O2switch (cPanel + Phusion Passenger)
# Ce fichier est requis par la fonction "Setup Python App" d'O2switch.

import sys
import os
from pathlib import Path

# Chemin de base de l'application (répertoire où se trouve ce fichier)
BASE_DIR = Path(__file__).resolve().parent

# S'assurer que le répertoire de l'application est dans le path Python
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# S'assurer que l'environnement virtuel est utilisé s'il existe
# O2switch place généralement l'application dans un venv créé via cPanel.
# Le path de l'interpréteur est géré par Passenger, mais on peut forcer
# l'ajout du site-packages si besoin.
venv_paths = [
    BASE_DIR / "venv" / "lib" / "python3.11" / "site-packages",
    BASE_DIR / "venv" / "lib" / "python3.10" / "site-packages",
    BASE_DIR / "venv" / "lib" / "python3.9" / "site-packages",
]
for venv_path in venv_paths:
    if venv_path.exists() and str(venv_path) not in sys.path:
        sys.path.insert(0, str(venv_path))

# Variables d'environnement par défaut utiles pour O2switch
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
os.environ.setdefault("PYTHONUNBUFFERED", "1")

# Importer l'application FastAPI
from main import app

# Passenger attend un objet WSGI appelable. FastAPI fournit une app ASGI,
# donc on l'encapsule via une simple passerelle WSGI minimale.
# Note : SSE/streaming fonctionne mieux avec polling (déjà géré côté client)
# car Passenger/WSGI n'est pas optimisé pour les connexions longues ASGI.
class PassengerWsgiWrapper:
    def __init__(self, asgi_app):
        self.asgi_app = asgi_app

    def __call__(self, environ, start_response):
        # Exécuter l'application ASGI de manière synchrone
        import asyncio
        from starlette.types import Scope, Receive, Send

        async def run_asgi():
            scope = {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.3"},
                "http_version": environ.get("SERVER_PROTOCOL", "HTTP/1.1").split("/")[1],
                "method": environ.get("REQUEST_METHOD", "GET"),
                "scheme": environ.get("wsgi.url_scheme", "http"),
                "path": environ.get("PATH_INFO", "/"),
                "raw_path": environ.get("PATH_INFO", "/").encode(),
                "query_string": environ.get("QUERY_STRING", "").encode(),
                "root_path": environ.get("SCRIPT_NAME", ""),
                "headers": [
                    (k.encode("latin-1").lower(), v.encode("latin-1"))
                    for k, v in environ.items()
                    if k.startswith("HTTP_")
                ],
                "server": (environ.get("SERVER_NAME", "localhost"), int(environ.get("SERVER_PORT", 80))),
                "client": (environ.get("REMOTE_ADDR", "127.0.0.1"), int(environ.get("REMOTE_PORT", 0))),
            }
            # Ajouter les headers non préfixés par HTTP_
            if "CONTENT_TYPE" in environ:
                scope["headers"].append((b"content-type", environ["CONTENT_TYPE"].encode("latin-1")))
            if "CONTENT_LENGTH" in environ:
                scope["headers"].append((b"content-length", environ["CONTENT_LENGTH"].encode("latin-1")))

            body_parts = []
            if environ.get("REQUEST_METHOD") in ("POST", "PUT", "PATCH", "DELETE"):
                wsgi_input = environ.get("wsgi.input")
                if wsgi_input:
                    content_length = int(environ.get("CONTENT_LENGTH", 0))
                    if content_length:
                        body_parts.append(wsgi_input.read(content_length))

            async def receive():
                if body_parts:
                    body = body_parts.pop(0)
                    return {"type": "http.request", "body": body, "more_body": False}
                return {"type": "http.request", "body": b"", "more_body": False}

            response_started = False
            response_body = []

            async def send(message):
                nonlocal response_started
                if message["type"] == "http.response.start":
                    response_started = True
                    status = message["status"]
                    headers = [
                        (k.decode("latin-1"), v.decode("latin-1"))
                        for k, v in message.get("headers", [])
                    ]
                    start_response(f"{status} {self._status_text(status)}", headers)
                elif message["type"] == "http.response.body":
                    response_body.append(message.get("body", b""))

            await self.asgi_app(scope, receive, send)
            return b"".join(response_body)

        loop = asyncio.new_event_loop()
        try:
            body = loop.run_until_complete(run_asgi())
            return [body]
        finally:
            loop.close()

    def _status_text(self, code):
        texts = {
            200: "OK", 301: "Moved Permanently", 302: "Found", 303: "See Other",
            304: "Not Modified", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
            404: "Not Found", 405: "Method Not Allowed", 429: "Too Many Requests", 500: "Internal Server Error"
        }
        return texts.get(code, "Unknown")

application = PassengerWsgiWrapper(app)
