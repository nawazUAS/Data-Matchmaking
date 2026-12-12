"""FastAPI-Anwendung. Start: `.venv/bin/python -m backend` (bindet nur an 127.0.0.1)."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .api.routes import router
from .config import Settings
from .container import Services, build_services

log = logging.getLogger("matchmaking")

# Eigener Ursprung für alles; keine externen Ressourcen (Schriften, Skripte, Bilder).
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")


def create_app(settings: Settings | None = None, services: Services | None = None) -> FastAPI:
    app = FastAPI(title="Data Matchmaking", version="2.0.0", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.services = services or build_services(settings)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        # Nur Feld und Kurzmeldung, keine Eingabewerte zurückspiegeln.
        details = [{"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"]} for e in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": "Ungültige Eingabe.", "errors": details[:10]})

    @app.exception_handler(Exception)
    async def unexpected(_: Request, exc: Exception) -> JSONResponse:
        log.error("Unerwarteter Fehler (%s)", type(exc).__name__, exc_info=True)
        return JSONResponse(status_code=500, content={"detail": "Interner Fehler. Bitte erneut versuchen."})

    app.include_router(router)
    images = app.state.services.settings.images_dir
    if images.is_dir():  # vor dem Frontend-Mount, sonst würde "/" die Route verdecken
        app.mount("/images", StaticFiles(directory=images), name="images")
    frontend = app.state.services.settings.frontend_dir
    if frontend.is_dir():
        app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
    return app


def get_app() -> FastAPI:
    return create_app()
