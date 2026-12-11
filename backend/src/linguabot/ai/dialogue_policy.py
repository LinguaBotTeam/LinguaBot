"""Conservative turn hints computed from the current learner message."""

import re

from linguabot.core.languages import DEFAULT_LANGUAGE, Language


_FAREWELLS: dict[Language, str] = {
    "en": r"(?:good\s?bye|bye)(?:\s+for\s+now)?",
    "ru": r"(?:до свидания|до встречи|пока)",
    "es": r"¡?(?:adiós|hasta luego|hasta pronto|hasta mañana|nos vemos)",
}
_FINAL_GOODBYES = {
    language: re.compile(rf"(?:^|[.!;,]\s*){words}[!.]*\s*$", re.IGNORECASE)
    for language, words in _FAREWELLS.items()
}


def is_explicit_goodbye(
    content: str, language: Language = DEFAULT_LANGUAGE
) -> bool:
    """Recognize a standalone final farewell, not a quoted vocabulary item."""
    return _FINAL_GOODBYES[language].search(content.strip()) is not None
