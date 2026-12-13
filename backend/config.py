"""Konfiguration aus Umgebungsvariablen (optional aus einer lokalen `.env`).

Der OpenAI-API-Key wird ausschließlich hier serverseitig gelesen. Er wird nie an das Frontend
ausgeliefert, nie geloggt und steht nie in der Repository-Konfiguration (`.env` ist in `.gitignore`).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Minimaler `.env`-Leser (KEY=VALUE). Bereits gesetzte Umgebungsvariablen haben Vorrang."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = field(default=None, repr=False)  # nie in repr/Logs
    openai_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"
    openai_timeout_s: float = 30.0
    datasets_path: Path = ROOT / "data" / "datasets.json"
    mapping_path: Path = ROOT / "data" / "mapping.json"
    frontend_dir: Path = ROOT / "frontend"
    images_dir: Path = ROOT / "images"  # Logos (Hochschule, Bundesbank), unverändert ausgeliefert
    cache_dir: Path = ROOT / ".cache"

    @property
    def llm_configured(self) -> bool:
        return bool(self.openai_api_key)


def load_settings() -> Settings:
    _load_dotenv(ROOT / ".env")
    key = (os.environ.get("OPENAI_API_KEY") or "").strip() or None
    return Settings(
        openai_api_key=key,
        openai_model=os.environ.get("OPENAI_MODEL", "").strip() or Settings.openai_model,
        embedding_model=os.environ.get("OPENAI_EMBEDDING_MODEL", "").strip() or Settings.embedding_model,
    )
