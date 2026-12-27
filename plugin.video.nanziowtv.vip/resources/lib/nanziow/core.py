# -*- coding: utf-8 -*-
"""Core playlist handling for NanziowTv-VIP.

Only user-configured HTTP(S) M3U sources are read. Playlist entries are
accepted only when their playback URLs use HTTP or HTTPS.
"""
import urllib.request
import xbmc
import xbmcaddon

ADDON = xbmcaddon.Addon()
MAX_PLAYLIST_BYTES = 8 * 1024 * 1024


def _valid_http_url(value):
    value = (value or "").strip()
    return value.startswith(("http://", "https://"))


def _read_playlist(url):
    if not _valid_http_url(url):
        return ""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "NanziowTv-VIP/0.1.1 Kodi M3U reader"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        data = response.read(MAX_PLAYLIST_BYTES + 1)
    if len(data) > MAX_PLAYLIST_BYTES:
        raise ValueError("Playlist troppo grande (limite 8 MiB)")
    return data.decode("utf-8-sig", errors="replace")


def _parse_m3u(content):
    """Return channel dictionaries from a standard EXTINF M3U playlist."""
    channels = []
    pending = None
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            title = line.split(",", 1)[-1].strip() if "," in line else "Canale"
            pending = title or "Canale"
            continue
        if line.startswith("#"):
            continue
        if pending is not None:
            if _valid_http_url(line):
                channels.append({"label": pending, "url": line})
            pending = None
    return channels


def build_menu():
    playlist_url = ADDON.getSetting("m3u_url").strip()
    if not playlist_url:
        return [{"label": "Apri Impostazioni e configura una playlist M3U", "url": ""}]
    try:
        content = _read_playlist(playlist_url)
        channels = _parse_m3u(content)
        if not channels:
            return [{"label": "Nessun canale HTTP/HTTPS valido trovato nella playlist", "url": ""}]
        return channels
    except Exception as exc:
        xbmc.log("NanziowTv-VIP playlist error: %s" % exc, xbmc.LOGERROR)
        return [{"label": "Errore nella lettura M3U: controlla URL e connessione", "url": ""}]
