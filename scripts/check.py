#!/usr/bin/env python3
"""Checks plugins.json, and with PhoeCord itself every entry that is new or changed.

    python scripts/check.py                       # the list only
    python scripts/check.py --base old.json --phoecord ./phoecord
        # and: download what changed, compare the hash, install it into an empty folder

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

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAX_LIST = 1024 * 1024
MAX_FILE = 32 * 1024 * 1024
RIGHTS = {"kv", "notify", "emit_send", "guilds", "fetch", "rest", "emit_dispatch", "plugins", "data"}
REPO = r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+"
NAME = r"[A-Za-z0-9._%+()-]+"
# A file that cannot change under the same link, or whose change the hash finds: a release's file
# or a file at one commit.
FILE = (rf"(?:{REPO}/releases/download/{NAME}/{NAME}"
        rf"|https://raw\.githubusercontent\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+/[0-9a-f]{{40}}/(?:{NAME}/)*{NAME})")
SEMVER = r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?"
TEXTS = {"name": 64, "author": 64, "description": 300}
NEEDED = {"id", "name", "author", "description", "version", "download", "sha256", "rights", "repo"}


def problems(text):
    """What is wrong with the list, in words; an empty list when nothing is."""
    if len(text.encode()) > MAX_LIST:
        return ["the list is larger than 1 MiB"]
    try:
        data = json.loads(text)
    except ValueError as e:
        return [f"not JSON: {e}"]
    if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("plugins"), list):
        return ['the file must be {"schema": 1, "plugins": [...]}']
    out = [f"unknown field {k!r}" for k in data.keys() - {"$schema", "schema", "plugins"}]
    ids = []
    for e in data["plugins"]:
        if not isinstance(e, dict):
            out.append("an entry is not an object")
            continue
        who = str(e.get("id"))
        ids.append(who)

        def bad(why):
            out.append(f"{who}: {why}")

        for k in sorted(NEEDED - e.keys()):
            bad(f"{k} is missing")
        for k in sorted(e.keys() - NEEDED - {"checked"}):
            bad(f"unknown field {k!r}")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", who):
            bad("id must be snake_case")
        for k, most in TEXTS.items():
            v = e.get(k)
            if k in e and (not isinstance(v, str) or not v.strip() or len(v) > most or not v.isprintable()):
                bad(f"{k} must be a text of 1 to {most} characters on one line")
        for k, rule, why in [
            ("version", SEMVER, "is not a version like 1.2.3"),
            ("sha256", r"[0-9a-f]{64}", "must be 64 lower-case hex digits"),
            ("repo", REPO, "must be https://github.com/<owner>/<name>"),
            ("download", FILE, "must be a file of a GitHub release, or one at a full commit"),
        ]:
            if k in e and not (isinstance(e[k], str) and re.fullmatch(rule, e[k])):
                bad(f"{k} {why}")
        rights = e.get("rights")
        if "rights" in e and not (isinstance(rights, list) and all(r in RIGHTS for r in rights) and len(set(rights)) == len(rights)):
            bad("rights has an unknown or a double name")
        if "checked" in e and not isinstance(e["checked"], bool):
            bad("checked must be true or false")
        path = str(e.get("download", "")).split("//", 1)[-1].split("/")
        if len(path) > 2 and "/".join(path[1:3]).lower() != "/".join(str(e.get("repo", "")).split("/")[3:5]).lower():
            bad("download and repo are not the same repository")
    out += [f"{i}: listed twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if ids != sorted(ids):
        out.append("the entries must be sorted by id")
    return out


def changed(old, new):
    """The entries whose file is not the one of before, and those newly called checked."""
    before = {e["id"]: e for e in old["plugins"]}
    same = ("version", "download", "sha256", "rights")
    return [e for e in new["plugins"] if e["id"] not in before or any(e[k] != before[e["id"]].get(k) for k in same)]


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
        # Without the fields that PhoeCord 1.6.7 and older do not know.
        local = {k: v for k, v in entry.items() if k not in ("repo", "checked")} | {"download": f"{base}/{name}"}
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
    wrong = problems(text)
    if wrong:
        sys.exit("\n".join(wrong))
    print("plugins.json: fine")
    if not args.base:
        return
    with open(args.base, encoding="utf-8") as f:
        todo = changed(json.load(f), json.loads(text))
    failed = False
    for e in todo:
        data = fetch(e["download"])
        real = hashlib.sha256(data).hexdigest()
        if real != e["sha256"]:
            print(f"{e['id']}: the file's SHA-256 is {real}")
            failed = True
            continue
        error, said = install(e, data, os.path.abspath(args.phoecord))
        print(f"== {e['id']} {e['version']}: {'refused' if error else 'installs'}\n{said}")
        failed |= error is not None
    if failed:
        sys.exit(1)
    print(f"{len(todo)} new or changed: all install")


if __name__ == "__main__":
    main()
