"""Lokaler Start: `.venv/bin/python -m backend` (nur 127.0.0.1)."""

from __future__ import annotations

import logging
import os

import uvicorn

from .main import create_app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(create_app(), host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
