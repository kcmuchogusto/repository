"""Base class for data source connectors."""

from __future__ import annotations

import hashlib
import json
import time
from abc import ABC, abstractmethod
from pathlib import Path

import requests

from config.settings import CACHE_DIR


class DataSourceBase(ABC):
    """Base class providing caching and HTTP helpers for data source connectors."""

    source_name: str = "unknown"

    def __init__(self, cache_ttl_hours: int = 168):
        self.cache_ttl_seconds = cache_ttl_hours * 3600
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "PropPredict-AU/0.1 (research)"})

    def _cache_key(self, url: str, params: dict | None = None) -> str:
        raw = url + json.dumps(params or {}, sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def _get_cached(self, cache_key: str) -> dict | list | None:
        cache_file = CACHE_DIR / f"{cache_key}.json"
        if not cache_file.exists():
            return None
        age = time.time() - cache_file.stat().st_mtime
        if age > self.cache_ttl_seconds:
            cache_file.unlink()
            return None
        with open(cache_file) as f:
            return json.load(f)

    def _set_cached(self, cache_key: str, data: dict | list) -> None:
        cache_file = CACHE_DIR / f"{cache_key}.json"
        with open(cache_file, "w") as f:
            json.dump(data, f)

    def _fetch_json(
        self, url: str, params: dict | None = None, use_cache: bool = True
    ) -> dict | list | None:
        cache_key = self._cache_key(url, params)

        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                return cached

        try:
            resp = self.session.get(url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if use_cache:
                self._set_cached(cache_key, data)
            return data
        except requests.RequestException as e:
            print(f"[{self.source_name}] Request failed for {url}: {e}")
            return None

    @abstractmethod
    def test_connection(self) -> bool:
        """Verify the data source is reachable."""
        ...
