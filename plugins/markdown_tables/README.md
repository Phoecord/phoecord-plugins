# MarkdownTables

> **Community plugin**, not made by the PhoeCord team. By TejasLamba2006, GPL-3.0-or-later, from <https://github.com/TejasLamba2006/phoecord-equicord-plugins> (commit `8bf76e9`). Install it from the PhoeCord window. A port of Equicord's MarkdownTables; original authors and port: yafyx, TejasLamba2006. Copyright (c) Vendicated and contributors.

```
| Item   | Cost |              Item   │ Cost
|:-------|-----:|              ───────┼─────
| Tea    |    5 |   becomes    Tea    │    5
| Coffee |   12 |              Coffee │   12
```

The result is a code block. It works for new messages, edits, loaded history and forwarded messages. No settings and no extra rights.

Differences from Equicord:

- Your own messages stay as you typed them. If they were changed, editing one would save the drawn table to Discord.
- A table with links, mentions or timestamps also stays as it is, because those would stop working inside a code block.
- Bold, underline and strikethrough marks in cells are dropped, and custom emoji become `:name:`.
- Tables wider than 90 characters get their cells wrapped. There is no scrolling and no Table/Raw switch.
- Tables in code blocks or spoilers are left alone.

Tested by its author with PhoeCord 1.6.5 on Linux and Phoenix 2.0.102204.
