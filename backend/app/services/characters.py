import json
from pathlib import Path

_DATA_DIR = Path(__file__).parent.parent.parent / "data"
_CACHE = None
_FIELDS_CACHE = None

def _load():
    global _CACHE
    if _CACHE is None:
        p = _DATA_DIR / "characters.json"
        _CACHE = json.loads(p.read_text(encoding="utf-8"))
    return _CACHE

def get_character_data(char_id: str) -> dict:
    data = _load()
    cid = char_id.lower()
    for c in data["characters"]:
        if c["id"] == cid:
            return c
    return {}

def get_character_fields(char_id: str) -> list:
    """캐릭터별 AI 분야 Top3 폴백 (pgvector 미가동 시)"""
    global _FIELDS_CACHE
    if _FIELDS_CACHE is None:
        p = _DATA_DIR / "character_fields.json"
        _FIELDS_CACHE = json.loads(p.read_text(encoding="utf-8"))
    return _FIELDS_CACHE.get(char_id.upper(), [])
