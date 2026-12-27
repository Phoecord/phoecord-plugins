#!/usr/bin/env python3
"""Tests of check.py: python scripts/test_check.py [path to phoecord, to try real installs too]"""

import hashlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # noqa: E402

PHOECORD = os.path.abspath(sys.argv.pop(1)) if len(sys.argv) > 1 else None
GOOD = {
    "id": "hello", "name": "Hello", "author": "you", "description": "Says hello.", "version": "1.0.0",
    "download": "https://github.com/you/hello/releases/download/v1.0.0/hello.js", "sha256": "0" * 64,
    "rights": ["notify"], "repo": "https://github.com/you/hello",
}
JS = b"/**\n * @name Hello\n * @version 1.0.0\n * @events MESSAGE_CREATE\n * @rights notify\n */\nexport default { onEvent() {} }\n"


def said(*entries):
    return "\n".join(check.problems(json.dumps({"schema": 1, "plugins": list(entries)})))


class Check(unittest.TestCase):
    def test_a_good_list(self):
        self.assertEqual(said(), "")
        self.assertEqual(said(GOOD, {**GOOD, "id": "world", "checked": True}), "")
        pinned = "https://raw.githubusercontent.com/you/hello/" + "a" * 40 + "/dist/hello.js"
        self.assertEqual(said({**GOOD, "download": pinned}), "")

    def test_wrong_entries(self):
        for field, value, words in [
            ("id", "Hello", "snake_case"),
            ("name", "", "name must be"),
            ("description", "a\nb", "description must be"),
            ("description", "x" * 301, "description must be"),
            ("author", "a\u202eb", "author must be"),
            ("version", "1.0", "not a version"),
            ("sha256", "A" * 64, "hex digits"),
            ("rights", ["root"], "unknown"),
            ("rights", ["kv", "kv"], "double"),
            ("checked", "yes", "true or false"),
            ("repo", "https://example.com/you/hello", "repo must be"),
            ("download", "https://example.com/hello.js", "download must be"),
            ("download", "https://github.com/you/hello/releases/latest/download/hello.js", "download must be"),
            ("download", "https://raw.githubusercontent.com/you/hello/main/hello.js", "download must be"),
            ("download", "https://github.com/other/hello/releases/download/v1/hello.js", "same repository"),
            ("extra", 1, "unknown field"),
        ]:
            self.assertIn(words, said({**GOOD, field: value}), (field, value))
        for field in check.NEEDED - {"id"}:
            self.assertIn(f"{field} is missing", said({k: v for k, v in GOOD.items() if k != field}))

    def test_the_order_and_doubles(self):
        other = {**GOOD, "id": "a"}
        self.assertIn("sorted", said(GOOD, other))
        self.assertIn("listed twice", said(GOOD, GOOD))

    def test_only_what_changed_is_tried(self):
        old = {"plugins": [GOOD]}
        self.assertEqual(check.changed(old, {"plugins": [{**GOOD, "description": "New words.", "checked": True}]}), [])
        newer = {**GOOD, "version": "1.0.1"}
        self.assertEqual(check.changed(old, {"plugins": [newer]}), [newer])
        self.assertEqual(check.changed({"plugins": []}, old), [GOOD])

    @unittest.skipUnless(PHOECORD, "no phoecord given")
    def test_phoecord_itself_has_the_last_word(self):
        entry = {**GOOD, "sha256": hashlib.sha256(JS).hexdigest(), "checked": True}
        self.assertIsNone(check.install(entry, JS, PHOECORD)[0])
        for wrong in [{"version": "1.0.1"}, {"id": "other"}, {"rights": []}, {"sha256": "0" * 64}]:
            self.assertIsNotNone(check.install({**entry, **wrong}, JS, PHOECORD)[0], wrong)
        builtin = JS.replace(b"@name Hello", b"@name ClearURLs\n * @id clear_urls")
        entry = {**entry, "id": "clear_urls", "sha256": hashlib.sha256(builtin).hexdigest()}
        self.assertIsNotNone(check.install(entry, builtin, PHOECORD)[0], "the id of a built-in plugin")


if __name__ == "__main__":
    unittest.main()
