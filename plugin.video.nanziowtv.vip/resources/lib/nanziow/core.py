# -*- coding: utf-8 -*-
"""Menu and playlist helpers for NanziowTv-VIP."""
import json
import os
import re
import urllib.request
from urllib.parse import urlsplit

import xbmc
import xbmcaddon
import xbmcvfs

ADDON = xbmcaddon.Addon()
MAX_PLAYLIST_BYTES = 8 * 1024 * 1024


def valid_http_url(value):
    value = (value or "").strip()
    if not value or any(ch in value for ch in "\r\n\t"):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme.lower() in ("http", "https") and bool(parsed.hostname) and parsed.username is None and parsed.password is None
    except ValueError:
        return False


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not valid_http_url(newurl):
            raise ValueError("Reindirizzamento verso un indirizzo non HTTP/HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _read_playlist(url):
    if not valid_http_url(url):
        raise ValueError("Inserisci un URL HTTP o HTTPS valido")
    opener = urllib.request.build_opener(SafeRedirectHandler())
    request = urllib.request.Request(url, headers={"User-Agent": "NanziowTv-VIP/0.2.0 Kodi M3U reader"})
    with opener.open(request, timeout=15) as response:
        if not valid_http_url(response.geturl()):
            raise ValueError("Indirizzo finale non valido")
        data = response.read(MAX_PLAYLIST_BYTES + 1)
    if len(data) > MAX_PLAYLIST_BYTES:
        raise ValueError("Playlist troppo grande (limite 8 MiB)")
    return data.decode("utf-8-sig", errors="replace")


def _parse_m3u(content):
    channels, pending = [], None
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            title = line.split(",", 1)[-1].strip() if "," in line else "Canale"
            attrs = {}
            for key, value in re.findall(r'([A-Za-z0-9_-]+)="([^"]*)"', line):
                attrs[key] = value
            pending = {"label": title or "Canale", "info": attrs}
        elif line.startswith("#"):
            continue
        elif pending is not None:
            if valid_http_url(line):
                channels.append({"label": pending["label"], "url": line, "info": pending["info"]})
            pending = None
    return channels


def _load_menu_config():
    addon_path = xbmcvfs.translatePath(ADDON.getAddonInfo("path"))
    menu_path = os.path.join(addon_path, "resources", "data", "menu.json")
    with open(menu_path, "r", encoding="utf-8") as menu_file:
        data = json.load(menu_file)
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("Configurazione menu non valida")
    return data


def get_menu_items(section="home"):
    for menu in _load_menu_config()["items"]:
        if menu.get("id") == section:
            return menu.get("items", [])
    return []


def get_playlist_items():
    playlist_url = ADDON.getSetting("m3u_url").strip()
    if not playlist_url:
        return [{"label": "Configura prima una playlist M3U nelle impostazioni", "action": "settings"}]
    try:
        channels = _parse_m3u(_read_playlist(playlist_url))
        epg_url = ADDON.getSetting("epg_url").strip()
        epg = {}
        if epg_url:
            try:
                from resources.lib.nanziow.epg import load_now_next
                epg = load_now_next(epg_url)
            except Exception as epg_error:
                xbmc.log("NanziowTv-VIP EPG error: %s" % epg_error, xbmc.LOGWARNING)
        if channels:
            result = []
            for channel in channels:
                attrs = channel.get("info", {})
                schedule = epg.get(attrs.get("tvg-id", ""), {})
                now_title, next_title = schedule.get("now", ""), schedule.get("next", "")
                info = dict(attrs)
                info["plot"] = ("In onda: " + now_title if now_title else "")
                if next_title:
                    info["plot"] += ("\\nProssimo: " if info["plot"] else "Prossimo: ") + next_title
                label = channel["label"] + ((" — " + now_title) if now_title else "")
                result.append({"label": label, "action": "play", "url": channel["url"], "info": info})
            return result
        return [{"label": "La playlist non contiene canali HTTP/HTTPS validi", "action": "settings"}]
    except Exception as exc:
        xbmc.log("NanziowTv-VIP playlist error: %s" % exc, xbmc.LOGERROR)
        return [{"label": "Impossibile leggere la playlist: controlla URL e connessione", "action": "settings"}]


def get_directory_items(section="home"):
    return get_playlist_items() if section == "live_channels" else get_menu_items(section)


def get_legacy_catalog_items(url=None, channel_index=None):
    """Load a user-configured MandraKodi-style JSON catalog safely."""
    from resources.lib.nanziow.legacy_catalog import fetch_catalog, catalog_items
    catalog_url = (url or ADDON.getSetting("legacy_catalog_url") or "").strip()
    if not catalog_url:
        return [{"label": "Configura l'URL JSON nelle impostazioni", "action": "settings"}]
    try:
        return catalog_items(fetch_catalog(catalog_url), channel_index=channel_index, source_url=catalog_url)
    except Exception as exc:
        xbmc.log("NanziowTv-VIP legacy catalog error: %s" % exc, xbmc.LOGERROR)
        return [{"label": "Catalogo non raggiungibile o non valido", "action": "message",
                 "message": "Controlla l'URL JSON, la connessione e il formato della sorgente."}]
