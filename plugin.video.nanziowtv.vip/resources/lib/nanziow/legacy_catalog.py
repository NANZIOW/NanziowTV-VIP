# -*- coding: utf-8 -*-
"""Safe interoperability layer for public MandraKodi-style JSON catalogs.

This module intentionally supports ordinary HTTP(S) catalogs and media URLs only.
It does not execute remote Python, resolve DRM-protected streams, or invoke private
MandraKodi account endpoints.
"""
import ipaddress
import json
import urllib.request
from urllib.parse import urlsplit


MAX_CATALOG_BYTES = 2 * 1024 * 1024


def _is_enabled(item):
    value = item.get("enabled", True)
    return value not in (False, 0, "0", "false", "False")


def valid_url(value):
    value = (value or "").strip()
    if not value or any(ch in value for ch in "\r\n\t"):
        return False
    try:
        p = urlsplit(value)
        host = (p.hostname or "").lower().rstrip(".")
        if p.scheme.lower() not in ("http", "https") or not host or p.username is not None or p.password is not None:
            return False
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
            return False
        try:
            address = ipaddress.ip_address(host)
            if not address.is_global:
                return False
        except ValueError:
            pass
        return True
    except ValueError:
        return False


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not valid_url(newurl):
            raise ValueError("Redirect non HTTP/HTTPS rifiutato")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_catalog(url):
    if not valid_url(url):
        raise ValueError("Configura un URL JSON HTTP/HTTPS valido")
    opener = urllib.request.build_opener(_SafeRedirect())
    req = urllib.request.Request(url, headers={"User-Agent": "NanziowTv-VIP/0.3.3"})
    with opener.open(req, timeout=15) as response:
        if not valid_url(response.geturl()):
            raise ValueError("URL finale non valido")
        raw = response.read(MAX_CATALOG_BYTES + 1)
    if len(raw) > MAX_CATALOG_BYTES:
        raise ValueError("Catalogo remoto oltre il limite di 2 MiB")
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("Formato catalogo non supportato")
    return data


def catalog_items(data, channel_index=None, source_url=None):
    """Translate legacy JSON items and channel groups to Nanziow records."""
    # MandraKodi radio.json: arrays grouped by region, with StreamUrl entries.
    radio_groups = data.get("radio")
    if channel_index is None and isinstance(radio_groups, list):
        output = []
        for group in radio_groups:
            entries = group if isinstance(group, list) else [group]
            for station in entries:
                if not isinstance(station, dict):
                    continue
                stream = station.get("StreamUrl") or station.get("url")
                if not valid_url(stream):
                    continue
                name = str(station.get("Name") or station.get("name") or "Radio")
                region = str(station.get("GroupName") or station.get("GroupId") or "")
                label = name + ((" — " + region) if region else "")
                output.append({"label": label, "action": "legacy_play", "url": stream,
                               "thumbnail": station.get("TvgLogo") or station.get("image", ""),
                               "fanart": ""})
        return output
    if channel_index is not None:
        channels = data.get("channels")
        if not isinstance(channels, list) or channel_index < 0 or channel_index >= len(channels):
            return []
        channel = channels[channel_index]
        if not isinstance(channel, dict) or not _is_enabled(channel):
            return []
        raw_items = channel.get("items", [])
        if not isinstance(raw_items, list):
            raw_items = []
    elif isinstance(data.get("channels"), list):
        result = []
        for index, channel in enumerate(data["channels"]):
            if not isinstance(channel, dict) or not _is_enabled(channel):
                continue
            title = str(channel.get("name") or channel.get("title") or ("Gruppo %d" % (index + 1)))
            result.append({"label": title, "action": "legacy_channel", "channel": index,
                           "url": source_url or "", "thumbnail": channel.get("thumbnail", ""),
                           "fanart": channel.get("fanart", "")})
        return result
    else:
        raw_items = data.get("items")
    if not isinstance(raw_items, list):
        return []
    output = []
    for raw in raw_items:
        if not isinstance(raw, dict) or not _is_enabled(raw):
            continue
        title = str(raw.get("title") or raw.get("name") or "Voce catalogo")
        title = title.replace("[B]", "").replace("[/B]", "").strip()
        thumb = raw.get("thumbnail", "")
        fanart = raw.get("fanart", "")
        folder_url = raw.get("externallink") or raw.get("externallink2")
        media_url = raw.get("link")
        if folder_url and valid_url(folder_url):
            output.append({"label": title, "action": "legacy_folder", "url": folder_url,
                           "thumbnail": thumb, "fanart": fanart})
        elif media_url and valid_url(media_url):
            output.append({"label": title, "action": "legacy_play", "url": media_url,
                           "thumbnail": thumb, "fanart": fanart})
        elif isinstance(raw.get("items"), list):
            output.append({"label": title, "action": "legacy_inline", "items": raw["items"],
                           "thumbnail": thumb, "fanart": fanart})
        elif str(raw.get("myresolve", "")).startswith("showMsg@@"):
            output.append({"label": title, "action": "message",
                           "message": str(raw.get("myresolve")).split("@@", 1)[1],
                           "thumbnail": thumb, "fanart": fanart})
        elif raw.get("myresolve") or raw.get("magnet") or raw.get("acelocal") or raw.get("acehls") or raw.get("f4m") or raw.get("ffmpeg_link") or raw.get("mpd"):
            output.append({"label": title + " (resolver non importato)", "action": "message",
                           "message": "Questa voce richiede un resolver, un protocollo o un servizio esterno non importato. I link protetti/DRM e gli accessi non autorizzati non vengono aggirati.",
                           "thumbnail": thumb, "fanart": fanart})
        elif raw.get("link"):
            output.append({"label": title, "action": "message",
                           "message": "Tipo di collegamento non supportato: è ammesso solo HTTP/HTTPS.",
                           "thumbnail": thumb, "fanart": fanart})
    return output
