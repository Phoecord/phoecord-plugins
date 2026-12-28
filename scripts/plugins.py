#!/usr/bin/env python3
"""The plugins in plugins/<id>/: what they say about themselves, and how each becomes the file people install.

    python scripts/plugins.py build <id> <folder for the files>     # one plugin
    python scripts/plugins.py release <folder for the files>        # every version plugins.json does not have yet
    python scripts/plugins.py list <folder with the files>          # writes plugins.json anew

`build` and `release` run the plugin's own build, so they belong where no secret is. Standard library only.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = "https://github.com/phoecord/phoecord-plugins"
RIGHTS = {"kv", "notify", "emit_send", "guilds", "fetch", "rest", "emit_dispatch", "plugins", "data"}
REPO = r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+"
ID = r"[a-z][a-z0-9_]{0,63}"
# Without `+build`: the version is part of a tag.
SEMVER = r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?"
MAX_FILES = 300
MAX_BYTES = 2 * 1024 * 1024
TEXT_TAGS = {"name", "id", "version", "description", "vencord", "license"}
LIST_TAGS = {"events", "rights", "fetch", "layers"}
KNOWN = TEXT_TAGS | LIST_TAGS | {"author", "api", "setting", "menu"}


class Wrong(Exception):
    """Something the author can put right; the text is for them."""


def ids(root=ROOT):
    top = os.path.join(root, "plugins")
    return sorted(n for n in os.listdir(top) if os.path.isdir(os.path.join(top, n))) if os.path.isdir(top) else []


def header(source):
    """The tags of a .js plugin's first comment, as PhoeCord reads them."""
    rest = source.removeprefix("\ufeff").lstrip()
    while rest.startswith("//"):
        rest = rest.partition("\n")[2].lstrip()
    end = rest.find("*/", 2)
    if not rest.startswith("/*") or end < 0:
        raise Wrong("plugin.js must start with a comment that names the plugin: /** @name ... */")
    tags = []
    for line in rest[2:end].split("\n"):
        for n, word in enumerate(line.strip().removeprefix("*").split()):
            tag = word[1:] if word.startswith("@") else None
            if tag in KNOWN:
                tags.append((tag, []))
            elif tag is not None and n == 0:
                raise Wrong(f"the header has a tag PhoeCord does not know: @{tag}")
            elif tags:
                tags[-1][1].append(word)
    out = {}
    for tag, words in tags:
        value = " ".join(words)
        if tag in TEXT_TAGS:
            out[tag] = value
        elif tag == "author":
            out.setdefault("authors", []).extend(a.strip() for a in value.split(",") if a.strip())
        elif tag in LIST_TAGS:
            out.setdefault(tag, []).extend(w for w in re.split(r"[\s,]+", value) if w)
    out.setdefault("id", "_".join(w for w in re.split(r"[^A-Za-z0-9]+", out.get("name", "")) if w).lower())
    out.setdefault("version", "0.1.0")
    return out


def files(folder):
    """Every file of the plugin: text, not too much of it, and nothing that leads out of the folder."""
    out, size = [], 0
    for at, dirs, names in os.walk(folder):
        for n in dirs + names:
            path = os.path.join(at, n)
            short = os.path.relpath(path, folder).replace(os.sep, "/")
            if os.path.islink(path):
                raise Wrong(f"{short} is a link; only plain files are taken")
            if n in dirs:
                continue
            with open(path, "rb") as f:
                data = f.read(MAX_BYTES + 1)
            size += len(data)
            try:
                if "\0" in data.decode("utf-8"):
                    raise ValueError
            except ValueError:
                raise Wrong(f"{short} is not text. Only source code is taken, and GitHub builds the rest") from None
            out.append(short)
            if len(out) > MAX_FILES or size > MAX_BYTES:
                raise Wrong(f"more than {MAX_FILES} files or {MAX_BYTES // 1024 // 1024} MiB")
    return sorted(out)


def kind(there):
    if "plugin.js" in there and "plugin.toml" not in there:
        return "js"
    if "plugin.toml" not in there:
        raise Wrong("no plugin.toml and no plugin.js in the folder")
    for main, lock, name in [("Cargo.toml", "Cargo.lock", "rust"), ("package.json", "package-lock.json", "ts")]:
        if main in there:
            if lock not in there:
                raise Wrong(f"{lock} is missing: without it nobody knows what the build takes in")
            return name
    raise Wrong("beside plugin.toml there must be Cargo.toml (Rust) or package.json (TypeScript)")


def read(pid, root=ROOT):
    """The plugin's entry for the list, without the hash."""
    folder = os.path.join(root, "plugins", pid)
    there = files(folder)
    what = kind(there)
    for needed in ("README.md", "LICENSE"):
        if needed not in there:
            raise Wrong(f"{needed} is missing")
    with open(os.path.join(folder, "plugin.js" if what == "js" else "plugin.toml"), encoding="utf-8") as f:
        text = f.read()
    try:
        m = header(text) if what == "js" else tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise Wrong(f"plugin.toml can't be read: {e}") from None
    origin = None
    if "source.json" in there:
        with open(os.path.join(folder, "source.json"), encoding="utf-8") as f:
            try:
                origin = json.load(f)
            except ValueError as e:
                raise Wrong(f"source.json is not JSON: {e}") from None
        if (not isinstance(origin, dict) or set(origin) - {"repo", "commit", "path"}
                or not re.fullmatch(REPO, str(origin.get("repo"))) or not re.fullmatch(r"[0-9a-f]{40}", str(origin.get("commit")))):
            raise Wrong('source.json must be {"repo": "https://github.com/you/plugin", "commit": "40 hex digits"}')
    if m.get("id") != pid or not re.fullmatch(ID, pid):
        raise Wrong(f"the folder must be called like the plugin's id, which is {m.get('id')!r} and must be snake_case")
    version = m.get("version")
    if not isinstance(version, str) or not re.fullmatch(SEMVER, version):
        raise Wrong(f"{version!r} is not a version like 1.2.3")
    rights = m.get("rights", [])
    if not isinstance(rights, list) or not all(isinstance(r, str) and r in RIGHTS for r in rights):
        raise Wrong(f"rights has a name PhoeCord does not know: {rights}")
    authors = m.get("authors") or ([origin["repo"].split("/")[3]] if origin else [])
    e = {"id": pid, "name": m.get("name"), "author": ", ".join(map(str, authors)), "description": m.get("description")}
    for k, most in {"name": 64, "author": 64, "description": 300}.items():
        v = e[k]
        if not isinstance(v, str) or not v.strip() or len(v) > most or not v.isprintable():
            raise Wrong(f"{k} must be a text of 1 to {most} characters on one line")
    end = "js" if what == "js" else "zip"
    return e | {
        "version": version, "download": f"{HERE}/releases/download/{pid}-{version}/{pid}.{end}", "rights": list(dict.fromkeys(rights)),
        "repo": f"{HERE}/tree/main/plugins/{pid}", "checked": True,
    }


def notes(pid, version, root=ROOT):
    """What CHANGELOG.md says about the version: the part under the heading that names it."""
    path = os.path.join(root, "plugins", pid, "CHANGELOG.md")
    if not os.path.isfile(path):
        return ""
    out, level = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f.read().splitlines():
            mark = re.match(r"(#+)\s+(.*)", line)
            if level and mark and len(mark[1]) <= level:
                break
            if level:
                out.append(line)
            elif mark and re.search(rf"(?<![\w.-]){re.escape(version)}(?![\w-]|\.\d)", mark[2]):
                level = len(mark[1])
    return "\n".join(out).strip()


def run(command, cwd):
    if os.name == "nt":
        command = [shutil.which(command[0]) or command[0], *command[1:]]
    if subprocess.run(command, cwd=cwd).returncode:
        raise Wrong(f"`{' '.join(command)}` failed")


def build(pid, out, root=ROOT):
    """Builds the plugin from a copy of its folder; the path of the file people install."""
    entry = read(pid, root)
    folder = os.path.join(root, "plugins", pid)
    there = files(folder)
    what = kind(there)
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, entry["download"].rsplit("/", 1)[1])
    if what == "js":
        shutil.copyfile(os.path.join(folder, "plugin.js"), target)
        return target
    with tempfile.TemporaryDirectory() as d:
        work = os.path.join(d, pid)
        shutil.copytree(folder, work)
        if what == "rust":
            made = os.path.join(d, "target")
            run(["cargo", "build", "--release", "--locked", "--target", "wasm32-wasip2", "--target-dir", made], work)
            made = os.path.join(made, "wasm32-wasip2", "release")
            wasm = [os.path.join(made, n) for n in os.listdir(made) if n.endswith(".wasm")]
        else:
            run(["npm", "ci", "--no-audit", "--no-fund"], work)
            run(["npm", "run", "build"], work)
            wasm = [p for p in [os.path.join(work, "plugin.wasm")] if os.path.isfile(p)]
        if len(wasm) != 1:
            raise Wrong(f"the build must make one .wasm, it made {len(wasm)}")
        pack = {"plugin.wasm": wasm[0]}
        # The texts come from the repository, not from what the build may have made of them.
        pack |= {n: os.path.join(folder, n) for n in there
                 if n in ("plugin.toml", "README.md", "LICENSE") or re.fullmatch(r"i18n/[A-Za-z_-]+\.ftl", n)}
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(pack):
                with open(pack[name], "rb") as f:
                    z.writestr(zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0)), f.read(), zipfile.ZIP_DEFLATED)
    return target


def load(root=ROOT):
    with open(os.path.join(root, "plugins.json"), encoding="utf-8") as f:
        return json.load(f)


def missing(root=ROOT):
    """The plugins whose version the list does not have."""
    listed = {e["id"]: e["version"] for e in load(root)["plugins"]}
    return [i for i in ids(root) if listed.get(i) != read(i, root)["version"]]


def relist(made, root=ROOT):
    """plugins.json for the folders that are there: known versions keep their hash, new ones get that of their file."""
    data = load(root)
    old = {e["id"]: e for e in data["plugins"]}
    new = []
    for i in ids(root):
        e = read(i, root)
        if i in old and old[i]["version"] == e["version"]:
            new.append(old[i])
            continue
        with open(os.path.join(made, e["download"].rsplit("/", 1)[1]), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        new.append(e | {"sha256": digest})
    data["plugins"] = new
    with open(os.path.join(root, "plugins.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def main(args):
    try:
        if len(args) == 3 and args[0] == "build":
            print(build(args[1], args[2]))
        elif len(args) == 2 and args[0] == "release":
            os.makedirs(args[1], exist_ok=True)
            with open(os.path.join(args[1], "tags.txt"), "w", encoding="utf-8", newline="\n") as f:
                for i in missing():
                    e = read(i)
                    name = os.path.basename(build(i, args[1]))
                    f.write(f"{e['download'].split('/')[-2]} {name}\n")
                    with open(os.path.join(args[1], f"{name}.md"), "w", encoding="utf-8", newline="\n") as n:
                        n.write(notes(i, e["version"]))
        elif len(args) == 2 and args[0] == "list":
            relist(args[1])
        else:
            sys.exit(__doc__)
    except Wrong as e:
        sys.exit(f"::error::{e}")


if __name__ == "__main__":
    main(sys.argv[1:])
