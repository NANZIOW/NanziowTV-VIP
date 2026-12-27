import importlib.util
import pathlib
import unittest

PATH = pathlib.Path("plugin.video.nanziowtv.vip/resources/lib/nanziow/resolver.py")
SPEC = importlib.util.spec_from_file_location("n_resolver", PATH)
resolver = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(resolver)


class ResolverTests(unittest.TestCase):
    def test_direct_http_and_https(self):
        self.assertEqual(resolver.resolve_media_url("https://media.example/video.mp4"), "https://media.example/video.mp4")
        self.assertEqual(resolver.resolve_media_url("http://radio.example/live"), "http://radio.example/live")

    def test_rejects_non_http_schemes(self):
        for value in ("file:///etc/passwd", "magnet:?xt=urn:test", "plugin://plugin.video.example"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    resolver.resolve_media_url(value)

    def test_rejects_credentials_and_control_chars(self):
        for value in ("https://user:pass@example.com/video", "https://example.com/a\\nInjected: yes"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    resolver.resolve_media_url(value)


if __name__ == "__main__":
    unittest.main()
