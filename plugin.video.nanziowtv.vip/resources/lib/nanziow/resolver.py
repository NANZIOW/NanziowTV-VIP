# -*- coding: utf-8 -*-
"""Safe local media resolver: direct HTTP(S) URLs only. No remote code execution."""
from urllib.parse import urlsplit


def resolve_media_url(value):
    """Return a direct HTTP(S) URL or raise ValueError."""
    url = (value or "").strip()
    if not url or any(ch in url for ch in "\r\n\t"):
        raise ValueError("Indirizzo multimediale vuoto o non valido")
    try:
        parsed = urlsplit(url)
        if parsed.scheme.lower() not in ("http", "https"):
            raise ValueError("Sono supportati solo collegamenti HTTP/HTTPS diretti")
        if not parsed.hostname or parsed.username is not None or parsed.password is not None:
            raise ValueError("Indirizzo multimediale non valido")
        if parsed.port is not None and not (1 <= parsed.port <= 65535):
            raise ValueError("Porta non valida")
    except ValueError as exc:
        raise ValueError("Indirizzo multimediale non valido: %s" % exc)
    return url
