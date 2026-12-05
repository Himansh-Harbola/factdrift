"""Fetch public pages, with a local cache so a check can be re-run offline."""
from __future__ import annotations

import gzip
import hashlib
import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

DEFAULT_UA = "Mozilla/5.0 (compatible; factdrift/0.1; +https://github.com/Himansh-Harbola/factdrift)"


@dataclass
class Page:
    url: str
    status: int
    body: str
    fetched_at: str


def _cache_path(cache_dir: Path, url: str) -> Path:
    return cache_dir / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".json")


def fetch(url: str, cache_dir: Path, offline: bool = False, user_agent: str = DEFAULT_UA,
          timeout: float = 30.0) -> Page:
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = _cache_path(cache_dir, url)
    if offline:
        if not path.exists():
            raise FileNotFoundError(f"no cached copy of {url}; run without --offline first")
        return Page(**json.loads(path.read_text(encoding="utf-8")))

    req = urllib.request.Request(url, headers={
        "User-Agent": user_agent,
        "Accept-Encoding": "gzip",
        "Accept-Language": "en;q=0.5",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            charset = resp.headers.get_content_charset() or "utf-8"
            page = Page(url, resp.status, raw.decode(charset, errors="replace"),
                        time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    except urllib.error.HTTPError as e:
        page = Page(url, e.code, "", time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    path.write_text(json.dumps(page.__dict__, ensure_ascii=False), encoding="utf-8")
    return page
