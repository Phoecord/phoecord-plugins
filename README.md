# PhoeCord plugins

The catalog of plugins made by the users of [PhoeCord](https://phoecord.dev). The source of every plugin is in
[plugins/](plugins). Somebody of the team reads it, GitHub builds it, and PhoeCord installs what came out: the file
people get is made from the code you see here.

## Add your plugin

The easy way: press **Add a plugin** in #plugins on [PhoeCord's Discord](https://discord.gg/dV3pVd2aDY) and paste the link
to your repository. The bot copies the source into a pull request, and finds your later versions by itself.

By hand, in a pull request: one folder, `plugins/<id>/`, called like the `id` of your plugin.

| Written in | What is in the folder |
|:---|:---|
| JavaScript | `plugin.js` |
| Rust | `plugin.toml`, `Cargo.toml`, `Cargo.lock`, `src/` |
| TypeScript | `plugin.toml`, `package.json`, `package-lock.json`, `src/`; `npm run build` makes `plugin.wasm` |

- `README.md` and `LICENSE` are always there: people have to know what it does, and we have to be allowed to share it.
- `CHANGELOG.md` if you like: the part under the heading with the version, such as `## 1.2.0`, becomes the notes of its
  release.
- Source code only, at most 300 files and 2 MiB. No `.wasm`, no archives, no pictures.
- Leave `plugins.json` alone. It is written after the merge.
- Your plugin lives in a repository of its own? Say so in `source.json`, and new versions are found there:
  `{"repo": "https://github.com/you/plugin", "commit": "the commit this copy is from"}`

An update is the same: the changed files and a higher `version`. How to write a plugin:
[the wiki](https://phoecord.dev/wiki/plugin-dev).

## What happens to a pull request

1. The check builds the plugin from its folder and installs it with the newest PhoeCord on an empty computer.
2. Somebody of the team reads the code. Nothing gets in without that, an update neither.
3. After the merge GitHub builds it once more, makes a release here and puts it into `plugins.json`, the list PhoeCord
   reads. The plugin gets a post in #unofficial-plugins on Discord.

A plugin is not taken, or taken out again, when it hides what it does, sends data somewhere its description does not
name, asks for rights it does not need, writes to people without being told to, or copies code without its licence.
**A check is not a guarantee.** Look at the rights yourself before you install.

You don't want your code here? Host [a source of your own](https://github.com/Nanda070/phoecord/blob/main/docs/plugins/publishing.md#a-source-of-your-own):
one link, and your friends install from it. PhoeCord says there that it has not read the code.

## From the catalog into PhoeCord

A good plugin can become part of PhoeCord. After a week in the catalog its author presses **Make it built-in** in
#plugins, or opens an issue here. The author has to agree in the issue and is named, and the plugin then leaves the
catalog.

## Something wrong with a plugin?

Bugs go to the author: the README of the plugin says where. If one does harm, open an issue here, or write to the team
through #modmail on Discord.
