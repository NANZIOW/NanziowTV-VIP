import importlib.util
import pathlib
import tempfile
import unittest

MODULE = pathlib.Path("plugin.video.nanziowtv.vip/resources/lib/nanziow/library.py")
SPEC = importlib.util.spec_from_file_location("n_library", MODULE)
library = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(library)


class LibraryTests(unittest.TestCase):
    def test_toggle_favorite_adds_then_removes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(pathlib.Path(folder) / "favorites.json")
            url = "https://media.example/live"
            self.assertTrue(library.toggle_favorite(path, "Canale", url))
            self.assertTrue(library.is_favorite(path, url))
            self.assertFalse(library.toggle_favorite(path, "Canale", url))
            self.assertFalse(library.is_favorite(path, url))

    def test_history_deduplicates_and_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(pathlib.Path(folder) / "history.json")
            library.add_history(path, "Uno", "https://media.example/1")
            library.add_history(path, "Due", "https://media.example/2")
            library.add_history(path, "Uno aggiornato", "https://media.example/1")
            items = library.list_favorites(path)
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["title"], "Uno aggiornato")
            library.clear_history(path)
            self.assertEqual(library.list_favorites(path), [])


if __name__ == "__main__":
    unittest.main()
