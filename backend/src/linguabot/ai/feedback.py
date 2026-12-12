"""
Describe edits deterministically and label optional tutor tips separately.
"""

from dataclasses import dataclass
from difflib import SequenceMatcher
import json
import re

from linguabot.ai.correction_policy import changes_personal_references
from linguabot.core.languages import DEFAULT_LANGUAGE, Language


_RUSSIAN = (
    "Предлагаемое исправление: {corrected}",
    "Изменения:",
    "Заменено {before} на {after}.",
    "Удалено {before}.",
    "Добавлено {after}.",
)
_SPANISH = (
    "Corrección sugerida: {corrected}",
    "Cambios:",
    "Se cambió {before} por {after}.",
    "Se eliminó {before}.",
    "Se añadió {after}.",
)


class FeedbackError(ValueError):
    """The complete correction cannot be represented by the public contract."""


@dataclass(frozen=True)
class _Edit:
    start: int
    end: int
    before: str
    after: str


def _find_edits(original: str, corrected: str) -> list[_Edit]:
    """
    Keep word, whitespace and punctuation tokens plus exact source offsets.
    """
    source = list(re.finditer(r"\w+|\s+|[^\w\s]", original))
    target = re.findall(r"\w+|\s+|[^\w\s]", corrected)
    offsets = [token.start() for token in source] + [len(original)]
    matcher = SequenceMatcher(
        a=[token.group() for token in source], b=target, autojunk=False
    )
    return [
        _Edit(
            start=offsets[first], end=offsets[last],
            before=original[offsets[first]:offsets[last]],
            after="".join(target[target_first:target_last]),
        )
        for operation, first, last, target_first, target_last in (
            matcher.get_opcodes()
        )
        if operation != "equal"
    ]


def build_correction(
    original: str, corrected: str | None, *,
    language: Language = DEFAULT_LANGUAGE, tip: str | None = None,
) -> str | None:
    """
    Render the entire proposal and every edit; do not certify its grammar.
    """
    if corrected is None or corrected == original:
        return None

    if language == "en" and changes_personal_references(original, corrected):
        return None

    suggestion, changes, replace, delete, insert = (
        _SPANISH if language == "es" else _RUSSIAN
    )
    lines = [
        suggestion.format(corrected=json.dumps(corrected, ensure_ascii=False)),
        changes,
    ]
    for number, edit in enumerate(_find_edits(original, corrected), start=1):
        before = json.dumps(edit.before, ensure_ascii=False)
        after = json.dumps(edit.after, ensure_ascii=False)
        if edit.before and edit.after:
            description = replace.format(before=before, after=after)
        elif edit.before:
            description = delete.format(before=before)
        else:
            description = insert.format(after=after)
        lines.append(f"{number}. {description}")
    feedback = "\n".join(lines)
    if tip and tip.strip():
        title = {"en": "Tutor tip", "ru": "Подсказка ИИ", "es": "Sugerencia"}[language]
        extra = f"\n{title} · {' '.join(tip.split())}"
        if len(feedback) + len(extra) <= 3000:
            feedback += extra
    if len(feedback) > 3000:
        raise FeedbackError(
            "Complete correction exceeds the feedback length limit."
        )
    try:
        feedback.encode("utf-8")
    except UnicodeEncodeError:
        raise FeedbackError(
            "Complete correction is not valid Unicode text."
        ) from None
    return feedback
