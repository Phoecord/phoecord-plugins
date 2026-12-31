# BlurNSFW

> **Community plugin**, not made by the PhoeCord team. By TejasLamba2006, GPL-3.0-or-later, from <https://github.com/TejasLamba2006/phoecord-equicord-plugins> (commit `8bf76e9`). Install it from the PhoeCord window. A port of Equicord's BlurNSFW; original authors and port: Ven, TejasLamba2006. Copyright (c) Vendicated and contributors.

Pictures and videos in NSFW channels, and in threads under them, show up as Discord spoilers.

| Setting | Default | |
|:---|:---|:---|
| `blurAllChannels` | `false` | Cover them in every channel |
| `ignoredChannels` | empty | Channel or category IDs to leave alone, separated by a space or a comma |

Differences from Equicord:

- You click to uncover instead of hovering, and there is no blur strength.
- Only uploaded files are covered. Previews of links are not.
- It works by adding `SPOILER_` to the file name your client sees, so a file you download may have that in its name.

It asks Discord's API once per channel you open whether the channel is NSFW, and covers the files if it gets no answer. If PhoeCord restarts while a channel is open, new files in it are not covered until the channel's messages load again.

Tested by its author with PhoeCord 1.6.5 on Linux and Phoenix 2.0.102204.
