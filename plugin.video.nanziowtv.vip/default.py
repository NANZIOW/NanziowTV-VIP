# -*- coding: utf-8 -*-
import sys
import xbmcgui
import xbmcplugin
from resources.lib.nanziow.core import build_menu, play_item

HANDLE = int(sys.argv[1])

def main():
    params = {}
    if len(sys.argv) > 2 and sys.argv[2]:
        from urllib.parse import parse_qs
        params = {k: v[0] for k, v in parse_qs(sys.argv[2].lstrip("?")).items()}
    if params.get("action") == "play":
        play_item(HANDLE, params.get("url", ""))
        return
    for entry in build_menu():
        item = xbmcgui.ListItem(label=entry["label"])
        if entry.get("url"):
            item.setProperty("IsPlayable", "true")
            xbmcplugin.addDirectoryItem(HANDLE, entry["url"], item, False)
        else:
            xbmcplugin.addDirectoryItem(HANDLE, sys.argv[0], item, True)
    xbmcplugin.endOfDirectory(HANDLE)

if __name__ == "__main__":
    main()
