# -*- coding: utf-8 -*-
import sys
from urllib.parse import parse_qs, urlencode

import xbmcgui
import xbmcplugin

from resources.lib.nanziow.core import build_menu

HANDLE = int(sys.argv[1])


def main():
    params = {}
    if len(sys.argv) > 2 and sys.argv[2]:
        params = {
            key: values[0]
            for key, values in parse_qs(sys.argv[2].lstrip("?")).items()
            if values
        }

    if params.get("action") == "play":
        media_url = params.get("url", "")
        if not media_url.startswith(("http://", "https://")):
            xbmcgui.Dialog().notification(
                "NanziowTv-VIP", "Indirizzo video non valido",
                xbmcgui.NOTIFICATION_WARNING
            )
            xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
            return
        item = xbmcgui.ListItem(path=media_url)
        item.setProperty("IsPlayable", "true")
        xbmcplugin.setResolvedUrl(HANDLE, True, item)
        return

    base_url = sys.argv[0]
    for entry in build_menu():
        label = entry.get("label", "Voce")
        media_url = entry.get("url", "")
        item = xbmcgui.ListItem(label=label)
        if media_url:
            item.setProperty("IsPlayable", "true")
            plugin_url = base_url + "?" + urlencode({
                "action": "play", "url": media_url
            })
            xbmcplugin.addDirectoryItem(HANDLE, plugin_url, item, False)
        else:
            xbmcplugin.addDirectoryItem(HANDLE, base_url, item, False)

    xbmcplugin.endOfDirectory(HANDLE)


if __name__ == "__main__":
    main()
