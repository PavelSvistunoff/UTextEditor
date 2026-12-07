"""Resolve the captured author writing language without Qt or provider I/O."""

from .prompts import detect_language

PROJECT_BRIEF_TEMPLATE = """Story premise:
[Describe the core idea or situation]

Genre:
[For example: mystery, fantasy, literary fiction]

Intended audience:
[Who do you imagine reading this?]

Tone and style:
[For example: hopeful, suspenseful, humorous, spare]

Themes or questions:
[What ideas would you like the story to explore?]

Main character(s):
[Who is central to the story, and what do they want?]

Setting:
[Where and when does the story take place?]

Central conflict:
[What stands in the way of the character(s)?]

Important events or turning points:
[Any scenes or developments you already have in mind]

Ending or open questions:
[What kind of ending do you want, or what is undecided?]

Structure preferences:
[Approximate chapter count, pacing, point of view, or other preferences]
"""

_TEMPLATE_LINES = frozenset(line.strip() for line in PROJECT_BRIEF_TEMPLATE.splitlines() if line.strip())
_TEMPLATE_HEADINGS = tuple(line for line in _TEMPLATE_LINES if line.endswith(":"))
_SUPPORTED_LANGUAGES = {"English", "Ukrainian"}


def resolve_writing_language(configured: str, brief: str, interface_language: str) -> str:
    if configured in _SUPPORTED_LANGUAGES:
        return configured
    authored = []
    for line in brief.splitlines():
        text = line.strip()
        if text in _TEMPLATE_LINES or (text.startswith("[Suggestion:") and text.endswith("]")):
            continue
        for heading in _TEMPLATE_HEADINGS:
            if text.startswith(heading):
                text = text[len(heading):].strip()
                break
        if text and text not in _TEMPLATE_LINES:
            authored.append(text)
    detected = detect_language("\n".join(authored))
    if detected in _SUPPORTED_LANGUAGES:
        return detected
    return "Ukrainian" if interface_language.replace("_", "-").lower().split("-")[0] == "uk" else "English"


def writing_language_instruction(language: str) -> str:
    if language not in _SUPPORTED_LANGUAGES:
        raise ValueError("Project generation needs a resolved English or Ukrainian writing language.")
    return (f"Write all new human-readable material in {language}. "
            "Keep schema keys, enums, template headings and markers unchanged. "
            "Preserve the author's wording, names and deliberate quotations. "
            "Do not translate or rewrite existing project content.\n\n")
