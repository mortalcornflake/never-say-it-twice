import unittest

from app.{{API_PKG}}.handlers import create_note, get_note


class HandlersTest(unittest.TestCase):
    def test_create_cleans_title(self):
        self.assertEqual(create_note("a", "  hello   world ")["title"], "hello world")

    def test_get_missing(self):
        self.assertIsNone(get_note("nope"))


if __name__ == "__main__":
    unittest.main()
