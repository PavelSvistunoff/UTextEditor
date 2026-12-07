"""Portable filenames for newly allocated manuscript and note paths."""

import re
import unicodedata

# Cabinet of Ministers Resolution No. 55; filename case and separators are
# additional application rules, not rules for spelling a person's legal name.
_LETTERS = dict(zip(
    "абвгґдежзиіклмнопрстуфхцчшщь",
    ("a", "b", "v", "h", "g", "d", "e", "zh", "z", "y", "i", "k", "l", "m", "n",
     "o", "p", "r", "s", "t", "u", "f", "kh", "ts", "ch", "sh", "shch", ""),
    strict=True,
))
_POSITIONAL = {"є": ("ye", "ie"), "ї": ("yi", "i"), "й": ("y", "i"),
               "ю": ("yu", "iu"), "я": ("ya", "ia")}
_UKRAINIAN = _LETTERS.keys() | _POSITIONAL.keys()
_APOSTROPHES = {"'", "’", "ʼ", "‘"}
_RESERVED = {"con", "prn", "aux", "nul", *(f"{kind}{number}" for kind in ("com", "lpt")
                                          for number in range(1, 10))}
_MAX_COMPONENT = 240


def project_slug(title: str) -> str:
    text = unicodedata.normalize("NFC", title).casefold()
    result = []
    inside_word = False
    for i, char in enumerate(text):
        previous = text[i - 1] if i else ""
        following = text[i + 1] if i + 1 < len(text) else ""
        if char in _POSITIONAL:
            result.append(_POSITIONAL[char][inside_word])
            inside_word = True
        elif char in _LETTERS:
            result.append("gh" if char == "г" and previous == "з" else _LETTERS[char])
            inside_word = True
        elif char in _APOSTROPHES and previous in _UKRAINIAN and following in _UKRAINIAN:
            continue
        else:
            result.append(char)
            inside_word = char.isascii() and char.isalnum()
    slug = re.sub(r"[^a-z0-9]+", "-", "".join(result)).strip("-") or "untitled"
    return f"file-{slug}" if slug in _RESERVED else slug


def filename_for_slug(slug: str, number: int = 1) -> str:
    suffix = ".txt" if number == 1 else f"-{number}.txt"
    return slug[:_MAX_COMPONENT - len(suffix)].rstrip("-") + suffix
