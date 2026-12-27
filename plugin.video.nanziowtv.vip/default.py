# -*- coding: utf-8 -*-
import base64
import json
import os
import sys
from urllib.parse import parse_qs, urlencode

import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon
import xbmcvfs

from resources.lib.nanziow.core import get_directory_items, get_legacy_catalog_items, valid_http_url
from resources.lib.nanziow.legacy_catalog import catalog_items
from resources.lib.nanziow.resolver import resolve_media_url
from resources.lib.nanziow import library

HANDLE = int(sys.argv[1])
ADDON_ID = "plugin.video.nanziowtv.vip"
ADDON = xbmcaddon.Addon(ADDON_ID)


def _library_file(name):
    profile = xbmcvfs.translatePath(ADDON.getAddonInfo("profile"))
    if not os.path.isdir(profile):
        os.makedirs(profile)
    return os.path.join(profile, name)


def _add_media_context(item, title, url):
    favorite = library.is_favorite(_library_file("favorites.json"), url)
    label = "Rimuovi dai preferiti" if favorite else "Aggiungi ai preferiti"
    command_url = _plugin_url("toggle_favorite", title=title, url=url)
    item.addContextMenuItems([(label, "RunPlugin(%s)" % command_url)])


def _show_saved_items(kind):
    path = _library_file("favorites.json" if kind == "favorites" else "history.json")
    entries = library.list_favorites(path)
    xbmcplugin.setContent(HANDLE, "videos")
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        url = entry.get("url", "")
        title = entry.get("title", "Contenuto")
        if not valid_http_url(url):
            continue
        item = xbmcgui.ListItem(label=title)
        item.setProperty("IsPlayable", "true")
        _add_media_context(item, title, url)
        xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("play", url=url, title=title), item, False)
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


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
                _add_media_context(item, label, media_url)
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("play", url=media_url, title=label), item, False)
        elif action == "catalog_setting":
            setting_id = entry.get("setting", "")
            catalog_url = ADDON.getSetting(setting_id).strip() if setting_id else ""
            if catalog_url:
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=catalog_url), item, True)
            else:
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text=entry.get("empty_message", "Configura prima una sorgente autorizzata.")), item, False)
        elif action == "legacy":
            catalog_url = entry.get("url", "") or ADDON.getSetting("legacy_catalog_url").strip()
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=catalog_url), item, True)
        elif action == "legacy_folder":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=entry.get("url", "")), item, True)
        elif action == "legacy_play":
            media_url = entry.get("url", "")
            if valid_http_url(media_url):
                item.setProperty("IsPlayable", "true")
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_play", url=media_url), item, False)
        elif action == "favorites":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("favorites"), item, True)
        elif action == "history":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("history"), item, True)
        elif action == "settings":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("settings"), item, False)
        elif action == "pvr_setup":
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("pvr_setup"), item, False)
        else:
            xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text=entry.get("message", "Sezione in preparazione")), item, False)
    xbmcplugin.endOfDirectory(HANDLE)


def _configure_pvr():
    m3u_url = ADDON.getSetting("m3u_url").strip()
    epg_url = ADDON.getSetting("epg_url").strip()
    if not valid_http_url(m3u_url):
        xbmcgui.Dialog().ok("NanziowTv-VIP", "Configura prima un URL M3U HTTP/HTTPS valido nelle impostazioni.")
        return
    if epg_url and not valid_http_url(epg_url):
        xbmcgui.Dialog().ok("NanziowTv-VIP", "L'URL EPG non è valido. Correggilo nelle impostazioni.")
        return
    try:
        pvr_addon = xbmcaddon.Addon("pvr.iptvsimple")
    except Exception:
        xbmcgui.Dialog().ok("NanziowTv-VIP", "IPTV Simple Client non è installato. Installalo dalla repository ufficiale Kodi e riprova.")
        return
    confirmed = xbmcgui.Dialog().yesno(
        "NanziowTv-VIP",
        "Vuoi configurare PVR IPTV Simple Client con la playlist e l'EPG impostate? Il riavvio del PVR può interrompere la visione in corso."
    )
    if not confirmed:
        return
    try:
        pvr_addon.setSetting("m3uPathType", "1")
        pvr_addon.setSetting("m3uUrl", m3u_url)
        pvr_addon.setSetting("epgUrl", epg_url)
        xbmc.executebuiltin("StopPVRManager")
        xbmc.sleep(1000)
        xbmc.executebuiltin("StartPVRManager")
        xbmcgui.Dialog().ok("NanziowTv-VIP", "Configurazione PVR salvata. Se IPTV Simple Client è disabilitato, abilitalo in Add-on → I miei add-on → Client PVR.")
    except Exception as pvr_error:
        xbmc.log("NanziowTv-VIP PVR setup error: %s" % pvr_error, xbmc.LOGERROR)
        xbmcgui.Dialog().ok("NanziowTv-VIP", "Non è stato possibile configurare IPTV Simple Client. Controlla che l'add-on sia abilitato e riprova.")


def main():
    params = _params()
    action = params.get("action", "")
    if action == "play":
        media_url = params.get("url", "")
        if not valid_http_url(media_url):
            xbmcgui.Dialog().notification("NanziowTv-VIP", "Indirizzo video non valido", xbmcgui.NOTIFICATION_WARNING)
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        try:
            media_url = resolve_media_url(media_url)
        except ValueError:
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        library.add_history(_library_file("history.json"), params.get("title", "Contenuto"), media_url)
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
        if params.get("data"):
            try:
                encoded = params.get("data", "")
                if len(encoded) > 50000:
                    raise ValueError("Sotto-menu troppo grande")
                inline_json = json.loads(base64.urlsafe_b64decode(encoded.encode("ascii")).decode("utf-8"))
                entries = catalog_items(inline_json)
            except Exception:
                entries = [{"label": "Sotto-menu JSON non valido", "action": "message",
                            "message": "Il sotto-menu incorporato non è valido o supera il limite consentito."}]
        else:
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
            elif action2 == "legacy_inline":
                inline_payload = base64.urlsafe_b64encode(
                    json.dumps({"items": entry.get("items", [])}, ensure_ascii=False).encode("utf-8")
                ).decode("ascii")
                if len(inline_payload) <= 50000:
                    xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", data=inline_payload), item, True)
                else:
                    xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text="Sotto-menu JSON troppo grande"), item, False)
            elif action2 == "legacy_channel":
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_folder", url=entry.get("url", ""), channel=entry.get("channel", 0)), item, True)
            elif action2 == "legacy_play" and valid_http_url(entry.get("url", "")):
                item.setProperty("IsPlayable", "true")
                _add_media_context(item, label, entry.get("url", ""))
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("legacy_play", url=entry.get("url", ""), title=label), item, False)
            elif action2 == "settings":
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("settings"), item, False)
            else:
                xbmcplugin.addDirectoryItem(HANDLE, _plugin_url("message", text=entry.get("message", "Voce non supportata")), item, False)
        xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)
    elif action == "legacy_play":
        media_url = params.get("url", "")
        if not valid_http_url(media_url):
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        try:
            media_url = resolve_media_url(media_url)
        except ValueError:
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        library.add_history(_library_file("history.json"), params.get("title", "Contenuto"), media_url)
        xbmcplugin.setResolvedUrl(HANDLE, True, xbmcgui.ListItem(path=media_url))
    elif action == "toggle_favorite":
        media_url = params.get("url", "")
        title = params.get("title", "Contenuto")
        if valid_http_url(media_url):
            added = library.toggle_favorite(_library_file("favorites.json"), title, media_url)
            xbmcgui.Dialog().notification("NanziowTv-VIP", "Aggiunto ai preferiti" if added else "Rimosso dai preferiti")
        xbmc.executebuiltin("Container.Refresh")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
    elif action == "favorites":
        _show_saved_items("favorites")
    elif action == "history":
        _show_saved_items("history")
    elif action == "pvr_setup":
        _configure_pvr()
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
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
