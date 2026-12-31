# BetterPlusReacts

> **Community plugin**, not made by the PhoeCord team. By TejasLamba2006, GPL-3.0-or-later, from <https://github.com/TejasLamba2006/phoecord-equicord-plugins> (commit `8bf76e9`). Install it from the PhoeCord window. A port of Equicord's BetterPlusReacts; original authors and port: Joona, TejasLamba2006. Copyright (c) Vendicated and contributors.

Type only pluses and one emoji, then send. The number of pluses picks the message, counting up from the newest. You can go back 100 messages.

**This plugin uses Discord's API as you.** It catches the message before it leaves, reads the last few messages of the channel, and adds the reaction from your account. Client mods are against Discord's terms, and automated calls carry some risk for the account. Each reaction takes two requests, and nothing happens unless you send such a message.

If the reaction fails (no permission, not enough messages, an emoji you cannot use), your text is not sent. The client should show it as a failed message, and the PhoeCord log says why. **If the plugin is off or has stopped, `++` and the emoji go out as an ordinary message.**

Differences from Equicord:

- The original changes the client's own `+:emoji:` command, including autocomplete. Here nothing changes while you type.
- Messages that only you can see, such as deleted ones kept by MessageLogger, are not counted.
- With FakeNitro on, an emoji it turns into a link is not recognised, so that message is sent.

There are no settings. The cleanup in the client after a reaction has not been seen live yet; the rest is covered by tests.

Tested by its author with PhoeCord 1.6.5 on Linux and Phoenix 2.0.102204.
