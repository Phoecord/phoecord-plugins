# Declutter

> **Community plugin**, not made by the PhoeCord team. By TejasLamba2006, GPL-3.0-or-later, from <https://github.com/TejasLamba2006/phoecord-equicord-plugins> (commit `8bf76e9`). Install it from the PhoeCord window. A port of Equicord's Declutter; original authors and port: Leon135, prism, Kyuuhachi, SomeAspy, TejasLamba2006. Copyright (c) Vendicated and contributors.

| Setting | Default | |
|:---|:---|:---|
| `removeNameplate` | `true` | Hide nameplates |
| `removeClanTag` | `true` | Hide server tags |
| `removeAvatarDecoration` | `false` | Hide avatar decorations. Has no effect while PhoeCord's Decor plugin is on |

This is a small part of the original. The gift button and the shop and quest rows are covered by PhoeCord's own HideNitroClutter. Profile effects, name styles, tooltips and the other options are not ported.

Your DM and friend lists arrive in one very large packet that does not fit in a plugin's memory. Declutter reads them from Discord's API (three requests) after each start and cleans them then, so nameplates and tags can show for a few seconds. Restart Discord after changing a setting to bring hidden things back.

Tested by its author with PhoeCord 1.6.5 on Linux and Phoenix 2.0.102204.
