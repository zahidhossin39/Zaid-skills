---
name: discord name writer
description: Convert text into small-caps unicode style (ᴀ ʙ ᴄ) commonly used for Discord display names, bios, and stylized text. Use this whenever the user asks to "make this small caps", "discordify" text, write something in "aesthetic"/"fancy" Discord font, or gives text and asks for it in this ᴛʜɪs ᴋɪɴᴅ ᴏꜰ style.
---

Convert every letter in the user's input text to its small-caps unicode equivalent using the exact mapping below. Apply this directly by character substitution — no code or script needed.

Mapping (case-insensitive: both `A` and `a` map to `ᴀ`):

```
A ᴀ   B ʙ   C ᴄ   D ᴅ   E ᴇ   F ꜰ   G ɢ   H ʜ   I ɪ   J ᴊ   K ᴋ   L ʟ   M ᴍ
N ɴ   O ᴏ   P ᴘ   Q ǫ   R ʀ   S s   T ᴛ   U ᴜ   V ᴠ   W ᴡ   X x   Y ʏ   Z ᴢ
```

Notes:
- `S` and `X` have no small-caps glyph — leave them as lowercase `s` / `x` regardless of input case.
- Numbers, spaces, punctuation, and emoji stay unchanged.
- Output only the converted text — no explanation needed unless the user asks for one.
