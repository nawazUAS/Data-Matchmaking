"""Embedding-Index über die Katalogtexte (OpenAI Embeddings, optional).

- Dataset-Vektoren werden einmal berechnet und lokal in `.cache/` gespeichert (Hash je Text und Modell).
- Fällt die API aus oder ist kein Key gesetzt, ist der Index nicht verfügbar; die Suche läuft dann nur
  mit BM25 (`keywords_only`) und weist das aus. Fehler werden kurz zwischengespeichert (Backoff), damit
  nicht jede Anfrage erneut auf die API wartet.
- Es werden nur Katalogtexte (Name, Kategorie, Teilbestände) und der Anforderungstext der Anfrage gesendet.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import threading
import time
from pathlib import Path
from typing import Protocol

from backend.core.catalog import Catalog, Dataset

log = logging.getLogger("matchmaking.embeddings")

BACKOFF_SECONDS = 60.0
BATCH_SIZE = 64


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class OpenAIEmbedder:
    """Dünner Wrapper um die OpenAI Embeddings API (Key nur serverseitig)."""

    def __init__(self, api_key: str, model: str, timeout_s: float = 30.0):
        from openai import OpenAI

        self.model = model
        self._client = OpenAI(api_key=api_key, timeout=timeout_s, max_retries=1)

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for i in range(0, len(texts), BATCH_SIZE):
            resp = self._client.embeddings.create(model=self.model, input=texts[i:i + BATCH_SIZE])
            vectors.extend(item.embedding for item in sorted(resp.data, key=lambda d: d.index))
        return vectors


def dataset_text(ds: Dataset) -> str:
    """Text eines Datensatzes für die semantische Suche (nur Katalogfelder)."""
    parts = "; ".join(
        f"{p.get('abbreviation', '')}: {p.get('description', '')[:300]}".strip(": ") for p in ds.parts)
    text = f"{ds.name} ({ds.abbreviation}). Category: {ds.category}. Periodicity: {ds.periodicity}."
    return text + (f" Components: {parts}" if parts else "")


def _normalize(v: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in v))
    return [x / norm for x in v] if norm else v


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class EmbeddingIndex:
    def __init__(self, catalog: Catalog, embedder: Embedder | None, model_name: str = "unknown",
                 cache_dir: Path | None = None):
        self.catalog = catalog
        self.embedder = embedder
        self.model_name = model_name
        self.cache_file = (cache_dir / "dataset_embeddings.json") if cache_dir else None
        self._vectors: dict[str, list[float]] = {}
        self._lock = threading.Lock()
        self._failed_until = 0.0

    @property
    def configured(self) -> bool:
        return self.embedder is not None

    def _hash(self, text: str) -> str:
        return hashlib.sha256(f"{self.model_name}\n{text}".encode()).hexdigest()

    def _load_cache(self) -> dict[str, dict]:
        if not self.cache_file or not self.cache_file.is_file():
            return {}
        try:
            data = json.loads(self.cache_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _save_cache(self, items: dict[str, dict]) -> None:
        if not self.cache_file:
            return
        try:
            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.cache_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(items), encoding="utf-8")
            os.replace(tmp, self.cache_file)
        except OSError:
            log.warning("Embedding-Cache konnte nicht geschrieben werden.")

    def ensure_ready(self) -> bool:
        """Stellt sicher, dass alle Dataset-Vektoren vorliegen. False = nicht verfügbar."""
        if self.embedder is None:
            return False
        if len(self._vectors) == len(self.catalog.datasets):
            return True
        with self._lock:
            if len(self._vectors) == len(self.catalog.datasets):
                return True
            if time.monotonic() < self._failed_until:
                return False
            cache = self._load_cache()
            vectors: dict[str, list[float]] = {}
            missing: list[tuple[str, str, str]] = []
            for ds in self.catalog.datasets:
                text = dataset_text(ds)
                h = self._hash(text)
                entry = cache.get(ds.abbreviation)
                if isinstance(entry, dict) and entry.get("hash") == h and isinstance(entry.get("vector"), list):
                    vectors[ds.abbreviation] = entry["vector"]
                else:
                    missing.append((ds.abbreviation, text, h))
            if missing:
                try:
                    new = self.embedder.embed([t for _, t, _ in missing])
                    if len(new) != len(missing):
                        raise ValueError("Unerwartete Anzahl Vektoren")
                except Exception as exc:  # API-Fehler, Timeout, Netzwerk: nur Klassenname loggen (kein Key-Leak)
                    log.warning("Embeddings nicht verfügbar (%s).", type(exc).__name__)
                    self._failed_until = time.monotonic() + BACKOFF_SECONDS
                    return False
                for (abbr, _, h), vec in zip(missing, new):
                    norm = _normalize([float(x) for x in vec])
                    vectors[abbr] = norm
                    cache[abbr] = {"hash": h, "vector": norm}
                self._save_cache(cache)
            self._vectors = {k: _normalize(v) for k, v in vectors.items()}
            return True

    def rank(self, queries: list[str], allowed: set[str] | None = None) -> list[list[tuple[str, float]]] | None:
        """Je Anfragetext eine absteigende Liste (Kürzel, Kosinus-Ähnlichkeit).

        None, wenn Embeddings nicht verfügbar sind (Aufrufer fällt auf BM25 zurück).
        """
        if not queries or time.monotonic() < self._failed_until or not self.ensure_ready():
            return None
        try:
            qvecs = self.embedder.embed(queries)  # type: ignore[union-attr]
        except Exception as exc:
            log.warning("Embedding der Anfrage fehlgeschlagen (%s).", type(exc).__name__)
            self._failed_until = time.monotonic() + BACKOFF_SECONDS
            return None
        result: list[list[tuple[str, float]]] = []
        for qv in qvecs:
            q = _normalize([float(x) for x in qv])
            sims = [(abbr, _dot(q, v)) for abbr, v in self._vectors.items() if allowed is None or abbr in allowed]
            sims.sort(key=lambda x: (-x[1], x[0]))
            result.append(sims)
        return result
