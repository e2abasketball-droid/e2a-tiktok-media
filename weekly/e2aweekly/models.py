"""Schema loading/validation and small shared helpers (shared contract: do not break signatures)."""
from __future__ import annotations
import datetime as _dt, hashlib, json, re, unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # weekly/
SCHEMAS = ROOT / "schemas"
DATA = ROOT / "data"

@lru_cache(None)
def schema(kind: str) -> dict:
    return json.loads((SCHEMAS / f"{kind}.schema.json").read_text())

def validate(kind: str, obj: dict) -> list[str]:
    """Return a list of human-readable errors ([] = valid). Never raises for invalid data."""
    import jsonschema
    v = jsonschema.Draft202012Validator(schema(kind))
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in v.iter_errors(obj)]

def slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")

def new_id(prefix: str, *parts: str, n: int = 10) -> str:
    """Deterministic id: same inputs → same id (idempotent re-collection)."""
    h = hashlib.sha1("|".join(p.strip().lower() for p in parts).encode()).hexdigest()[:n]
    return f"{prefix}_{h}"

def today() -> str:
    return _dt.date.today().isoformat()

def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()

def load_json(rel: str):
    return json.loads((ROOT / rel).read_text())
