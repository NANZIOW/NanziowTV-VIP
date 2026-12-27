# -*- coding: utf-8 -*-
"""Local favorites and playback history for NanziowTv-VIP."""
import json
import os
import tempfile

MAX_HISTORY = 100


def _load(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            value = json.load(handle)
        return value if isinstance(value, list) else []
    except (OSError, ValueError, TypeError):
        return []


def _save(path, value):
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory)
    fd, temporary = tempfile.mkstemp(prefix=".nanz_temp_", dir=directory or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def list_favorites(path):
    return _load(path)


def is_favorite(path, url):
    return any(isinstance(item, dict) and item.get("url") == url for item in _load(path))


def toggle_favorite(path, title, url):
    items = [item for item in _load(path) if isinstance(item, dict) and item.get("url") != url]
    removed = len(items) != len(_load(path))
    if not removed:
        items.insert(0, {"title": str(title)[:300], "url": url})
    _save(path, items)
    return not removed


def add_history(path, title, url):
    items = [item for item in _load(path) if isinstance(item, dict) and item.get("url") != url]
    items.insert(0, {"title": str(title)[:300], "url": url})
    _save(path, items[:MAX_HISTORY])


def clear_history(path):
    _save(path, [])
