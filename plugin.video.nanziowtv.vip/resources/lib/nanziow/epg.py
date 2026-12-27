# -*- coding: utf-8 -*-
"""Small, bounded XMLTV now/next reader for user-supplied EPG feeds."""
import datetime
import urllib.request
import xml.etree.ElementTree as ET

from resources.lib.nanziow.core import valid_http_url, SafeRedirectHandler

MAX_EPG_BYTES = 10 * 1024 * 1024


def _parse_xmltv_time(value):
    value = (value or "").strip()
    if not value:
        return None
    parts = value.split()
    stamp = parts[0]
    offset = parts[1] if len(parts) > 1 else "+0000"
    try:
        dt = datetime.datetime.strptime(stamp + offset, "%Y%m%d%H%M%S%z")
        return dt.astimezone(datetime.timezone.utc)
    except ValueError:
        return None


def load_now_next(url):
    if not valid_http_url(url):
        return {}
    opener = urllib.request.build_opener(SafeRedirectHandler())
    request = urllib.request.Request(url, headers={"User-Agent": "NanziowTv-VIP/0.3.2"})
    with opener.open(request, timeout=20) as response:
        if not valid_http_url(response.geturl()):
            raise ValueError("EPG URL finale non valido")
        raw = response.read(MAX_EPG_BYTES + 1)
    if len(raw) > MAX_EPG_BYTES:
        raise ValueError("EPG oltre il limite di 10 MiB")
    now = datetime.datetime.now(datetime.timezone.utc)
    result = {}
    root = ET.fromstring(raw)
    for programme in root.iter("programme"):
        channel_id = programme.attrib.get("channel")
        if not channel_id:
            continue
        start = _parse_xmltv_time(programme.attrib.get("start"))
        stop = _parse_xmltv_time(programme.attrib.get("stop"))
        if not start or not stop:
            continue
        title_node = programme.find("title")
        title = (title_node.text or "").strip() if title_node is not None else ""
        if not title:
            continue
        slot = result.setdefault(channel_id, {"now": "", "next": ""})
        if start <= now < stop:
            slot["now"] = title
        elif start > now and not slot["next"]:
            slot["next"] = title
    return result
