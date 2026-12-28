#!/usr/bin/env python3
"""Tests of plugins.py and check.py: python scripts/test_check.py [path to phoecord, to try real installs too]"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # noqa: E402
import plugins  # noqa: E402

PHOECORD = os.path.abspath(sys.argv.pop(1)) if len(sys.argv) > 1 else None
JS = """/**
 * @name Hello
 * @version 1.0.0
 * @description Says hello.
 * @author you
 * @events MESSAGE_CREATE
 * @rights notify
 */
export default { onEvent() {} }
"""
TOML = 'id = "world"\nname = "World"\nversion = "0.2.0"\ndescription = "Says more."\nauthors = ["a", "b"]\nrights = ["kv"]\napi = 1\n'


class Catalog(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.put("plugins.json", '{"schema": 1, "plugins": []}')
        self.put("plugins/hello/plugin.js", JS)
        self.put("plugins/hello/README.md", "Hello")
        self.put("plugins/hello/LICENSE", "MIT")

    def put(self, path, text, root=None):
        path = os.path.join(root or self.root, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(text if isinstance(text, bytes) else text.encode())

    def rust(self):
        self.put("plugins/world/plugin.toml", TOML)
        for n in ("README.md", "LICENSE", "Cargo.toml", "Cargo.lock", "i18n/en.ftl", "src/lib.rs"):
            self.put(f"plugins/world/{n}", n)

    def copy(self):
        base = os.path.join(tempfile.mkdtemp(), "base")
        self.addCleanup(shutil.rmtree, os.path.dirname(base))
        shutil.copytree(self.root, base)
        return base

    def publish(self):
        with tempfile.TemporaryDirectory() as d:
            for i in plugins.missing(self.root):
                plugins.build(i, d, self.root)
            plugins.relist(d, self.root)

    def said(self):
        with open(os.path.join(self.root, "plugins.json"), encoding="utf-8") as f:
            return "\n".join(check.folders(self.root) + check.problems(f.read(), self.root))

    def test_a_js_plugin_from_its_folder_into_the_list(self):
        self.assertEqual(self.said(), "")
        self.publish()
        self.assertEqual(self.said(), "")
        [e] = plugins.load(self.root)["plugins"]
        self.assertEqual(e, {
            "id": "hello", "name": "Hello", "author": "you", "description": "Says hello.", "version": "1.0.0",
            "download": plugins.HERE + "/releases/download/hello-1.0.0/hello.js", "rights": ["notify"],
            "repo": plugins.HERE + "/tree/main/plugins/hello", "checked": True, "sha256": hashlib.sha256(JS.encode()).hexdigest(),
        })
        self.assertEqual(plugins.missing(self.root), [])

    def test_a_removed_folder_leaves_the_list(self):
        self.publish()
        shutil.rmtree(os.path.join(self.root, "plugins/hello"))
        self.assertEqual(self.said(), "", "the list follows after the merge")
        self.publish()
        self.assertEqual(plugins.load(self.root)["plugins"], [])

    def test_a_rust_plugin_is_packed_with_its_texts_only(self):
        self.rust()

        def cargo(command, cwd):
            self.assertIn("--locked", command)
            made = os.path.join(command[command.index("--target-dir") + 1], "wasm32-wasip2", "release")
            os.makedirs(made)
            for name, data in [(os.path.join(made, "world.wasm"), "code"), (os.path.join(cwd, "README.md"), "changed by the build")]:
                with open(name, "w") as f:
                    f.write(data)

        with mock.patch.object(plugins, "run", cargo), tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(plugins.build("world", d, self.root)) as z:
                self.assertEqual(z.namelist(), ["LICENSE", "README.md", "i18n/en.ftl", "plugin.toml", "plugin.wasm"])
                self.assertEqual((z.read("README.md"), z.read("plugin.wasm")), (b"README.md", b"code"))
        self.assertEqual(plugins.read("world", self.root)["author"], "a, b")

    def test_the_notes_of_a_release_are_its_part_of_the_changelog(self):
        self.assertEqual(plugins.notes("hello", "1.0.0", self.root), "")
        self.put("plugins/hello/CHANGELOG.md", "# Changelog\n\n## [1.0.0] - 2026-12-28\n\n### Added\n- a\n\n## 0.1.0\n- old\n\n## 11.0.0-beta\n- other\n")
        self.assertEqual(plugins.notes("hello", "1.0.0", self.root), "### Added\n- a")
        self.assertEqual(plugins.notes("hello", "0.1.0", self.root), "- old")
        self.assertEqual(plugins.notes("hello", "11.0.0", self.root), "", "a beta is another version")
        self.assertEqual(plugins.notes("hello", "2.0.0", self.root), "")

    def test_folders_that_are_refused(self):
        self.rust()
        for path, text, words in [
            ("plugins/world/plugin.wasm", b"\0asm\xff", "not text"),
            ("plugins/world/big.txt", "x" * (plugins.MAX_BYTES + 1), "MiB"),
            ("plugins/world/source.json", '{"repo": "https://example.com/a/b", "commit": "x"}', "source.json must be"),
            ("plugins/world/plugin.toml", TOML.replace("world", "other"), "called like the plugin's id"),
            ("plugins/world/plugin.toml", TOML.replace("0.2.0", "0.2"), "not a version"),
            ("plugins/world/plugin.toml", TOML.replace('"kv"', '"root"'), "does not know"),
            ("plugins/world/plugin.toml", TOML.replace("Says more.", ""), "description must be"),
            ("plugins/world/plugin.toml", TOML.replace("World", "W\u202eorld"), "name must be"),
            ("plugins/world/plugin.toml", "id =", "can't be read"),
            ("plugins/hello/plugin.js", "export default {}", "must start with a comment"),
            ("plugins/hello/plugin.js", JS.replace("@events", "@evnts"), "@evnts"),
        ]:
            whole = os.path.join(self.root, path)
            before = None
            if os.path.exists(whole):
                with open(whole, "rb") as f:
                    before = f.read()
            self.put(path, text)
            self.assertIn(words, self.said(), path)
            os.remove(whole) if before is None else self.put(path, before)
        for path in ("README.md", "LICENSE", "Cargo.lock", "Cargo.toml", "plugin.toml"):
            os.rename(os.path.join(self.root, "plugins/world", path), os.path.join(self.root, "away"))
            self.assertIn("plugins/world: ", self.said(), path)
            os.rename(os.path.join(self.root, "away"), os.path.join(self.root, "plugins/world", path))
        self.assertEqual(self.said(), "")

    def test_the_list_says_what_the_folder_says(self):
        self.publish()
        good = plugins.load(self.root)
        for field, value, words in [
            ("rights", [], "rights is not what"),
            ("name", "Other", "name is not what"),
            ("checked", False, "checked is not what"),
            ("sha256", "A" * 64, "hex digits"),
            ("download", "https://github.com/you/hello/releases/download/hello-1.0.0/hello.js", "own release"),
            ("extra", 1, "exactly the fields"),
        ]:
            bad = json.loads(json.dumps(good))
            bad["plugins"][0][field] = value
            self.assertIn(words, "\n".join(check.problems(json.dumps(bad), self.root)), field)
        self.assertIn("listed twice", "\n".join(check.problems(json.dumps({**good, "plugins": good["plugins"] * 2}), self.root)))

    def test_what_a_pull_request_changes(self):
        base = self.copy()
        self.assertEqual(check.steps(self.root, base), ([], [], []))
        self.rust()
        self.assertEqual(check.steps(self.root, base), (["world"], [], []), "a new plugin is built")
        shutil.rmtree(os.path.join(self.root, "plugins/world"))
        self.publish()
        entry = plugins.load(self.root)["plugins"]
        self.assertEqual(check.steps(self.root, base), ([], entry, []), "the publish workflow's own change is tried")
        base = self.copy()
        self.put("plugins/hello/plugin.js", JS + "// more")
        self.assertIn("new version", check.steps(self.root, base)[2][0])
        self.put("plugins/hello/plugin.js", JS.replace("1.0.0", "1.0.1"))
        self.assertEqual(check.steps(self.root, base), (["hello"], [], []))
        entry[0]["sha256"] = "0" * 64
        entry[0]["version"] = "9.0.0"
        self.put("plugins.json", json.dumps({"schema": 1, "plugins": entry}))
        self.assertIn("written by the publish workflow", check.steps(self.root, base)[2][0])
        self.put("plugins.json", '{"schema": 1, "plugins": []}')
        self.assertIn("stays in the list", check.steps(self.root, base)[2][0])

    @unittest.skipUnless(PHOECORD, "no phoecord given")
    def test_phoecord_itself_has_the_last_word(self):
        self.publish()
        [entry], data = plugins.load(self.root)["plugins"], JS.encode()
        self.assertIsNone(check.install(entry, data, PHOECORD)[0])
        for wrong in [{"version": "1.0.1"}, {"id": "other"}, {"rights": []}, {"sha256": "0" * 64}]:
            self.assertIsNotNone(check.install({**entry, **wrong}, data, PHOECORD)[0], wrong)
        builtin = JS.replace("@name Hello", "@name ClearURLs\n * @id clear_urls").encode()
        entry = {**entry, "id": "clear_urls", "sha256": hashlib.sha256(builtin).hexdigest()}
        self.assertIsNotNone(check.install(entry, builtin, PHOECORD)[0], "the id of a built-in plugin")


if __name__ == "__main__":
    unittest.main()
