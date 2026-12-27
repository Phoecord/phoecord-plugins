# PhoeCord plugins

The catalog of plugins made by the users of [PhoeCord](https://phoecord.dev). PhoeCord reads
[plugins.json](plugins.json) from here and installs from it. The plugins themselves stay in their authors'
repositories; the list holds a link, a SHA-256 and the rights each one asks for.

## Add your plugin

The easy way: press **Add a plugin** in #plugins on [PhoeCord's Discord](https://discord.gg/cheterin) and paste the link
to your repository. The bot reads your package and opens the pull request. It also finds your later releases by itself.

By hand, in a pull request: one entry in `plugins.json`, sorted by `id`.

```json
{
  "id": "hello",
  "name": "Hello",
  "author": "you",
  "description": "Says hello.",
  "version": "1.0.0",
  "download": "https://github.com/you/hello/releases/download/v1.0.0/hello.zip",
  "sha256": "64 lower-case hex digits",
  "rights": ["notify"],
  "repo": "https://github.com/you/hello"
}
```

- The source is public, with a licence, and the file is in a **release** of the same repository.
- `id`, `version` and `rights` are the same as in `plugin.toml` or in the header of a `.js` plugin.
- Leave `checked` out: I add it after reading the code.

How to write and pack a plugin: [the wiki](https://phoecord.dev/wiki/plugin-dev).

## What happens to a pull request

1. The check installs the plugin with the newest PhoeCord on an empty computer: hash, id, version, rights, and whether
   the code loads.
2. Somebody of the team reads the code of that version. Then the entry gets `"checked": true` and is merged.
3. The plugin gets a post in #unofficial-plugins on Discord.

`checked` belongs to one version. A new version is read again.

A plugin is not taken, or taken out again, when it hides what it does, sends data somewhere its description does not
name, asks for rights it does not need, writes to people without being told to, or copies code without its licence.
**A check is not a guarantee.** Look at the rights yourself before you install.

## From the catalog into PhoeCord

A good plugin can become part of PhoeCord. After a week in the catalog its author presses **Make it built-in** in
#plugins, or opens an issue here. The owner of the repository has to agree in the issue; the author is named, and the
plugin then leaves the catalog.

## Something wrong with a plugin?

Bugs go to the plugin's own repository. If one does harm, open an issue here, or write to the team through #modmail on Discord.
