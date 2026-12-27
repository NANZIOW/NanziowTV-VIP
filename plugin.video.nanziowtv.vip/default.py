# -*- coding: utf-8 -*-
import sys
from urllib.parse import parse_qs, urlencode

import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon

from resources.lib.nanziow.core import get_directory_items, get_legacy_catalog_items, valid_http_url

HANDLE = int(sys.argv[1])
ADDON_ID = "plugin.video.nanziowtv.vip"
ADDON = xbmcaddon.Addon(ADDON_ID)


def _params():
    if len(sys.argv) < 3 or not sys.argv[2]:
        return {}
    return {key: values[0] for key, values in parse_qs(sys.argv[2].lstrip("?")).items() if values}


def _plugin_url(action, **kwargs):
    params = {"action": action}
    params.update(kwargs)
    return sys.argv[0] + "?" + urlencode(params)


def _show_directory(section):
    xbmcplugin.setContent(HANDLE, "videos")
    for entry in get_directory_items(section):
        label = entry.get("label", "Voce")
        action = entry.get("action", "message")
        item = xbmcgui.ListItem(label=label)
        info = entry.get("info")
        if isinstance(info, dict):
            item.setInfo("video", {"title": label, "genre": info.get("group-title", ""), "plot": info.get("plot", "")})
        thumb = entry.get("thumbnail", "")
        fanart = entry.get("fanart", "")
        if thumb or fanart:
            item.setArt({"thumb": thumb, "icon": thumb, "fanart": fanart})
        if action == "folder":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("folder", section=entry.get("target", "home")), item, True)
        elif action == "play":
            media_url = entry.get("url", "")
            if valid_http_url(media_url):
                item.setProperty("IsPlayable", "true")
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("play", url=media_url), item, False)
        elif action == "legacy":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder"), item, True)
        elif action == "legacy_folder":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=entry.get("url", "")), item, True)
        elif action == "legacy_play":
            media_url = entry.get("url", "")
            if valid_http_url(media_url):
                item.setProperty("IsPlayable", "true")
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_play", url=media_url), item, False)
        elif action == "settings":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("settings"), item, False)
        else:
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text=entry.get("message", "Sezione in preparazione")), item, False)
    xbmcplugin.endOfDirectory(HANDLE)


def main():
    params = _params()
    action = params.get("action", "")
    if action == "play":
        media_url = params.get("url", "")
        if not valid_http_url(media_url):
            xbmcgui.Dialog().notification("NanziowTv-VIP", "Indirizzo video non valido", xbmcgui.NOTIFICATION_WARNING)
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        play_item = xbmcgui.ListItem(path=media_url)
        play_item.setProperty("IsPlayable", "true")
        xbmcplugin.setResolvedUrl(HANDLE, True, play_item)
    elif action == "folder":
        _show_directory(params.get("section", "home"))
    elif action == "legacy_folder":
        channel_value = params.get("channel")
        try:
            channel_index = int(channel_value) if channel_value is not None else None
        except ValueError:
            channel_index = None
        entries = get_legacy_catalog_items(params.get("url") or None, channel_index)
        xbmcplugin.setContent(HANDLE, "videos")
        for entry in entries:
            label = entry.get("label", "Voce")
            item = xbmcgui.ListItem(label=label)
            thumb, fanart = entry.get("thumbnail", ""), entry.get("fanart", "")
            if thumb or fanart:
                item.setArt({"thumb": thumb, "icon": thumb, "fanart": fanart})
            action2 = entry.get("action", "message")
            if action2 == "legacy_folder":
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=entry.get("url", "")), item, True)
            elif action2 == "legacy_channel":
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=entry.get("url", ""), channel=entry.get("channel", 0)), item, True)
            elif action2 == "legacy_play" and valid_http_url(entry.get("url", "")):
                item.setProperty("IsPlayable", "true")
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_play", url=entry.get("url", "")), item, False)
            elif action2 == "settings":
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("settings"), item, False)
            else:
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text=entry.get("message", "Voce non supportata")), item, False)
        xbmcplugin.endOfDirectory(HANDLE)
    elif action == "legacy_play":
        media_url = params.get("url", "")
        if not valid_http_url(media_url):
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        xbmcplugin.setResolvedUrl(HANDLE, True, xbmcgui.ListItem(path=media_url))
    elif action == "settings":
        xbmc.executebuiltin("Addon.OpenSettings(%s)" % ADDON_ID)
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
    elif action == "message":
        xbmcgui.Dialog().ok("NanziowTv-VIP", params.get("text", "Sezione in preparazione"))
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
    else:
        _show_directory("home")


if __name__ == "__main__":
    main()
