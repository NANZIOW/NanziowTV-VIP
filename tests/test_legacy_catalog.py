import importlib.util
import pathlib
import unittest

MODULE_PATH = pathlib.Path("plugin.video.nanziowtv.vip/resources/lib/nanziow/legacy_catalog.py")
SPEC = importlib.util.spec_from_file_location("legacy_catalog", MODULE_PATH)
legacy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(legacy)


class LegacyCatalogTests(unittest.TestCase):
    def test_url_validation(self):
        self.assertTrue(legacy.valid_url("https://example.com/catalog.json"))
        self.assertFalse(legacy.valid_url("file:///etc/passwd"))
        self.assertFalse(legacy.valid_url("https://user:pass@example.com/feed"))
        self.assertFalse(legacy.valid_url("http://127.0.0.1/private"))
        self.assertFalse(legacy.valid_url("http://localhost/feed"))

    def test_disabled_numeric_items_are_filtered(self):
        data = {"items": [
            {"title": "Disabled", "link": "https://example.com/a.m3u8", "enabled": 0},
            {"title": "Enabled", "link": "https://example.com/b.m3u8", "enabled": 1},
        ]}
        items = legacy.catalog_items(data)
        self.assertEqual([item["label"] for item in items], ["Enabled"])

    def test_folder_and_message_mapping(self):
        data = {"items": [
            {"title": "Folder", "externallink": "https://example.com/folder.json"},
            {"title": "Info", "myresolve": "showMsg@@Hello"},
        ]}
        items = legacy.catalog_items(data)
        self.assertEqual(items[0]["action"], "legacy_folder")
        self.assertEqual(items[1]["action"], "message")
        self.assertEqual(items[1]["message"], "Hello")

    def test_channels_groups(self):
        data = {"channels": [
            {"name": "Disabled", "enabled": 0, "items": []},
            {"name": "Sport", "enabled": 1, "items": [
                {"title": "Live", "link": "https://example.com/live.m3u8"}
            ]},
        ]}
        groups = legacy.catalog_items(data, source_url="https://example.com/root.json")
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["label"], "Sport")
        channels = legacy.catalog_items(data, channel_index=1)
        self.assertEqual(channels[0]["action"], "legacy_play")

    def test_mandrakodi_radio_json(self):
        data = {"radio": [[
            {"Name": "Radio Uno", "GroupName": "Lombardia",
             "StreamUrl": "https://radio.example/stream.mp3",
             "TvgLogo": "https://radio.example/logo.png"},
            {"Name": "Invalid", "GroupName": "Lombardia",
             "StreamUrl": "file:///etc/passwd"}
        ]]}
        items = legacy.catalog_items(data)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["label"], "Radio Uno — Lombardia")
        self.assertEqual(items[0]["action"], "legacy_play")
        self.assertEqual(items[0]["url"], "https://radio.example/stream.mp3")

    def test_nested_inline_items(self):
        data = {"items": [{"title": "Nested", "items": [
            {"title": "Video", "link": "https://example.com/video.mp4"}
        ]}]}
        nested = legacy.catalog_items(data)
        self.assertEqual(nested[0]["action"], "legacy_inline")
        children = legacy.catalog_items({"items": nested[0]["items"]})
        self.assertEqual(children[0]["action"], "legacy_play")


if __name__ == "__main__":
    unittest.main()
