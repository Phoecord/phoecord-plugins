# Starcord: text formatting plugin for Discord Phoenix

> **Community plugin**, not made by the PhoeCord team. By _starweaver_, GPL-3.0-or-later, from <https://github.com/starweaveriscool/starcord> (commit `fa1c4ed`). Install it from the PhoeCord window.

Starcord by `_starweaver_`. A Rust and WebAssembly plugin for [PhoeCord](https://github.com/Nanda070/phoecord), a third-party mod loader for Discord Phoenix. Type `!ok`, a command and your text, and the message is formatted as you send it: 122 commands and presets for Markdown, lists, tables, sorting, letter case, message templates and code blocks. It does not run in stock Discord or in Equicord.

| You type | Discord gets |
|---|---|
| `!ok kebab Blue Sky` | `blue-sky` |
| `!ok bold hello` | `**hello**` |
| `!ok unembed https://example.org` | `<https://example.org>` |

Commands also work on several lines:

~~~text
!ok natural item10        !ok bug A|B|C
item2
item1

becomes                   becomes

item1                     **Observed** • A
item2                     **Expected** • B
item10                    **Steps** • C
~~~

It asks PhoeCord for no rights, stores nothing and has no telemetry. [See all 122 commands](https://github.com/starweaveriscool/starcord/blob/fa1c4edc1758716afb277a07128b396fa4914d90/Commands.md).

**Every result is public.** Discord receives the rewritten text as a normal message. There is no private preview. If a command is misspelled or refused, your raw `!ok ...` text is posted instead. Never use it on secrets.

Status: version 0.4.0 is tested in PhoeCord's own plugin runtime and with PhoeCord's command-line tool. It has not been tested live in Discord Phoenix.

## Exact behavior

Put one space after the command name, then your text. Use Shift+Enter for more lines.

- **natural** sorts lines so that `item2` comes before `item10`. Lines are trimmed and blank lines dropped. Runs of the digits 0-9 compare by value at any length. Everything else compares by Unicode scalar value, so it is case-sensitive like `sort`. `a01` and `a1` are equal and keep their input order. Duplicates stay. Signs and decimals are not parsed: `1.10` sorts after `1.9`.
- **table** turns `A|B` lines into Markdown table text inside a code fence. The first line is the header. Write `\|` for a literal pipe; it stays escaped in the output. A pipe directly after any backslash counts as escaped, so put a space between a cell's final backslash and the separator. Empty cells are allowed. Columns are not padded. Rows with different cell counts, or text with three backticks, are refused.
- **wrap80** wraps each line at 80 characters. It counts Unicode scalar values, so some emoji count as more than one. Lines break only at whitespace, never at a no-break space, so an 81-character word stays whole. Your line breaks and blank lines stay; runs of spaces and indentation collapse.
- **graphemes** counts characters as a reader sees them, so a family emoji or an accented letter is 1. Spaces and line breaks count. `count` still counts Unicode scalar values.
- **readtime** counts words separated by spaces and divides by 200 words per minute, rounded up.
- **freq** lists each different line with how often it appears, most common first. Ties keep their first-seen order. Lines are trimmed, blank lines dropped, and case matters.
- **tabs** replaces tabs with spaces up to the next multiple of 4 columns. Each visible character counts as one column, so wide characters may not line up.
- **nfc** joins letters and separate accents into single characters (Unicode NFC). Look-alikes such as `ﬁ` stay.
- **checklist** moves open items above done items and otherwise keeps their order. It reads `☐`, `☑`, `[ ]` and `[x]`, with or without `- ` or `* ` in front. Indentation is dropped. If any line is not a checklist item, the text is refused.
- **embed** removes the `<` and `>` around `http` and `https` links, so Discord can show previews again. Mentions, emoji and timestamps stay. Text with no such link is refused.
- **timestamp** turns Unix seconds into a Discord time that each reader sees in their own time zone. It takes one whole number, from year 1 to 9999. Milliseconds are refused.

These pass through unchanged, which means **the raw text is posted**: unknown commands, blank text, any `@` in the text, commands over 8000 UTF-8 bytes, results over 2000 UTF-16 units, and refused input. Message edits and every other request are never touched.

Starcord uses one PhoeCord event, message creation (`POST /channels/*/messages`), and asks for no rights. It stores nothing, logs nothing and sends no extra messages.

## Credits and license

Starcord is GPL-3.0-or-later; see [LICENSE](https://github.com/starweaveriscool/starcord/blob/fa1c4edc1758716afb277a07128b396fa4914d90/LICENSE). It includes PhoeCord's plugin interface files (MIT, see [MIT-sdk.txt](https://github.com/starweaveriscool/starcord/blob/fa1c4edc1758716afb277a07128b396fa4914d90/MIT-sdk.txt)) and adapts the message handling pattern of [PhoeCord's ClearURLs example](https://github.com/Nanda070/phoecord/tree/bc45d021958c448f08639a0b204ac5c2ef3fdf7e/examples/plugins/clear_urls) by Cheterin Group and contributors. Plugin descriptions in `audit/equicord-audit.csv` come from [Equicord](https://github.com/Equicord/Equicord/tree/3da8577e4f10acaf1a170c0e4b2bcac9771b7f47/src) (GPL-3.0). No Equicord code is included. Unicode support comes from [unicode-segmentation](https://github.com/unicode-rs/unicode-segmentation), [unicode-normalization](https://github.com/unicode-rs/unicode-normalization) and [tinyvec](https://github.com/Lokathor/tinyvec); see [LICENSES-unicode.txt](https://github.com/starweaveriscool/starcord/blob/fa1c4edc1758716afb277a07128b396fa4914d90/LICENSES-unicode.txt).

## Third-party notices

~~~text
MIT License

Copyright (c) 2026 Cheterin Group

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

Applies to crates/phoecord-plugin-sdk, wit/ and docs/_template/code/ only.

Starcord contains code from these crates, each used under the MIT license:
unicode-segmentation 1.14.0, unicode-normalization 0.1.26 and tinyvec 1.13.3.
Their Unicode data tables are under the Unicode License V3.


unicode-segmentation and unicode-normalization

Copyright (c) 2015 The Rust Project Developers

Permission is hereby granted, free of charge, to any
person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the
Software without restriction, including without
limitation the rights to use, copy, modify, merge,
publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software
is furnished to do so, subject to the following
conditions:

The above copyright notice and this permission notice
shall be included in all copies or substantial portions
of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF
ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED
TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT
SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR
IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.


tinyvec

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.


Unicode data

UNICODE LICENSE V3

COPYRIGHT AND PERMISSION NOTICE

Copyright © 1991-2023 Unicode, Inc.

NOTICE TO USER: Carefully read the following legal agreement. BY
DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

Permission is hereby granted, free of charge, to any person obtaining a
copy of data files and any associated documentation (the "Data Files") or
software and any associated documentation (the "Software") to deal in the
Data Files or Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, and/or sell
copies of the Data Files or Software, and to permit persons to whom the
Data Files or Software are furnished to do so, provided that either (a)
this copyright and permission notice appear with all copies of the Data
Files or Software, or (b) this copyright and permission notice appear in
associated Documentation.

THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
THIRD PARTY RIGHTS.

IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
FILES OR SOFTWARE.

Except as contained in this notice, the name of a copyright holder shall
not be used in advertising or otherwise to promote the sale, use or other
dealings in these Data Files or Software without prior written
authorization of the copyright holder.
~~~
