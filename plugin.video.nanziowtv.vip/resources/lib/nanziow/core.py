# -*- coding: utf-8 -*-
import json
import os
import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon

ADDON = xbmcaddon.Addon()
BASE = ADDON.getAddonInfo("path")

def build_menu():
    path = os.path.join(BASE, "resources", "data", "menu.json")
    try:
        with open(path, "r", encoding="utf-8") as stream:
            data = json.load(stream)
        return [x for x in data if isinstance(x, dict) and x.get("label")] if isinstance(data, list) else []
    except Exception as exc:
        xbmc.log("NanziowTv-VIP menu error: %s" % exc, xbmc.LOGERROR)
        return []

def play_item(handle, url):
    if not url.startswith(("http://", "https://")):
        xbmcgui.Dialog().notification("NanziowTv-VIP", "URL non valido", xbmcgui.NOTIFICATION_WARNING)
        xbmcplugin.setResolvedUrl(handle, False, xbmcgui.ListItem())
        return
    item = xbmcgui.ListItem(path=url)
    item.setProperty("IsPlayable", "true")
    xbmcplugin.setResolvedUrl(handle, True, item)
