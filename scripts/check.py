#!/usr/bin/env python3
"""Checks the plugins in plugins/ and the list made of them, plugins.json.

    python scripts/check.py                       # the folders and the list
    python scripts/check.py --base ../base --phoecord ./phoecord
        # and, against a copy of the branch before: builds and installs every plugin whose folder
        # changed, downloads and installs every entry of the list that did

The install is PhoeCord's own: it checks the hash, the id, the version and the rights, refuses the
id of a built-in plugin and loads the code in the sandbox. Standard library only.
"""

import argparse
import functools
import hashlib
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugins  # noqa: E402

ROOT = plugins.ROOT
MAX_LIST = 1024 * 1024
MAX_FILE = 32 * 1024 * 1024
FIELDS = {"id", "name", "author", "description", "version", "download", "sha256", "rights", "repo", "checked"}


def folders(root):
    """What is wrong with the plugins' folders, in words."""
    out = []
    for i in plugins.ids(root):
        try:
            plugins.read(i, root)
        except plugins.Wrong as e:
            out.append(f"plugins/{i}: {e}")
    return out


def problems(text, root):
    """What is wrong with the list. An entry says what its folder says; a folder whose version is
    newer than the list is fine, the list follows after the merge."""
    if len(text.encode()) > MAX_LIST:
        return ["the list is larger than 1 MiB"]
    try:
        data = json.loads(text)
    except ValueError as e:
        return [f"not JSON: {e}"]
    if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("plugins"), list):
        return ['the file must be {"schema": 1, "plugins": [...]}']
    out = [f"unknown field {k!r}" for k in data.keys() - {"$schema", "schema", "plugins"}]
    names, there = [], plugins.ids(root)
    for e in data["plugins"]:
        if not isinstance(e, dict) or set(e) != FIELDS:
            out.append(f"an entry needs exactly the fields {', '.join(sorted(FIELDS))}: {str(e)[:80]}")
            continue
        who = str(e["id"])
        names.append(who)
        if not re.fullmatch(plugins.ID, who):
            out.append(f"{who}: id must be snake_case")
            continue
        if not isinstance(e["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", e["sha256"]):
            out.append(f"{who}: sha256 must be 64 lower-case hex digits")
        link = f"{plugins.HERE}/releases/download/{who}-{e['version']}/{who}."
        if e["download"] not in (link + "zip", link + "js"):
            out.append(f"{who}: download must be this repository's own release of that version")
        if who in there:
            try:
                says = plugins.read(who, root)
            except plugins.Wrong:
                continue  # `folders` names it
            if says["version"] == e["version"]:
                out += [f"{who}: {k} is not what plugins/{who} says" for k in says if says[k] != e[k]]
    out += [f"{i}: listed twice" for i in sorted({i for i in names if names.count(i) > 1})]
    if names != sorted(names):
        out.append("the entries must be sorted by id")
    return out


def content(pid, root):
    """The files of a plugin, to see whether it changed."""
    folder = os.path.join(root, "plugins", pid)
    if not os.path.isdir(folder):
        return None
    out = {}
    for n in plugins.files(folder):
        with open(os.path.join(folder, n), "rb") as f:
            out[n] = f.read()
    return out


def steps(root, base):
    """What a pull request changes: the folders to build, the entries to try, and what is wrong with the change."""
    was = {e["id"]: e for e in plugins.load(base)["plugins"]}
    now = {e["id"]: e for e in plugins.load(root)["plugins"]}
    here = plugins.ids(root)
    build = [i for i in here if content(i, root) != content(i, base)]
    wrong = [f"plugins/{i} changed: give it a new version, {was[i]['version']} is out already"
             for i in build if i in was and plugins.read(i, root)["version"] == was[i]["version"]]
    entries = [e for i, e in now.items() if e != was.get(i)]
    for e in entries:
        if e["id"] not in here or plugins.read(e["id"], root)["version"] != e["version"]:
            wrong.append(f"{e['id']}: plugins.json is written by the publish workflow after the merge; leave it as it was")
    wrong += [f"{i}: its folder is still there, so it stays in the list" for i in was if i not in now and i in here]
    return build, entries, wrong


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "phoecord-plugins"}), timeout=60) as r:
        data = r.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        sys.exit(f"{url}: larger than 32 MiB")
    return data


def install(entry, data, phoecord):
    """PhoeCord's own install of `entry` from a local copy of the list. Its output when it refuses."""
    with tempfile.TemporaryDirectory() as d:
        web = os.path.join(d, "web")
        os.mkdir(web)
        name = "plugin.js" if urllib.parse.urlsplit(entry["download"]).path.endswith(".js") else "plugin.zip"
        with open(os.path.join(web, name), "wb") as f:
            f.write(data)
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=web))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        local = {k: v for k, v in entry.items() if k != "repo"} | {"download": f"{base}/{name}"}
        with open(os.path.join(web, "plugins.json"), "w", encoding="utf-8") as f:
            json.dump({"schema": 1, "plugins": [local]}, f)
        env = os.environ | {"PHOECORD_CATALOG_URL": f"{base}/plugins.json", "PHOECORD_DATA": os.path.join(d, "data"),
                            "PHOECORD_CONFIG": os.path.join(d, "config.toml")}
        try:
            done = subprocess.run([phoecord, "install", entry["id"], "--yes"], env=env, timeout=300, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            server.shutdown()
            server.server_close()
        said = done.stdout.decode("utf-8", "replace")
        there = os.path.isdir(os.path.join(d, "data", "plugins", entry["id"]))
        return (None if done.returncode == 0 and there else said or "PhoeCord did not install it"), said


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--base")
    args.add_argument("--phoecord")
    args = args.parse_args()
    with open(os.path.join(ROOT, "plugins.json"), encoding="utf-8") as f:
        text = f.read()
    wrong = folders(ROOT) or problems(text, ROOT)
    if wrong:
        sys.exit("\n".join(wrong))
    print(f"{len(plugins.ids())} plugins and the list: fine")
    if not args.base:
        return
    build, entries, wrong = steps(ROOT, args.base)
    if wrong:
        sys.exit("\n".join(wrong))
    failed = False

    def attempt(entry, data, what):
        nonlocal failed
        error, said = install(entry, data, os.path.abspath(args.phoecord))
        print(f"== {entry['id']} {entry['version']}, {what}: {'refused' if error else 'installs'}\n{said}", flush=True)
        failed |= error is not None

    for i in build:
        entry = plugins.read(i)
        with tempfile.TemporaryDirectory() as d:
            try:
                with open(plugins.build(i, d), "rb") as f:
                    data = f.read()
            except plugins.Wrong as e:
                print(f"== {i}: {e}")
                failed = True
                continue
        attempt(entry | {"sha256": hashlib.sha256(data).hexdigest()}, data, "built from its folder")
    for e in entries:
        attempt(e, fetch(e["download"]), "the released file")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
