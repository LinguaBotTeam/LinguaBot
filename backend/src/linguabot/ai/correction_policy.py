"""Reject explicit replacements of the learner's personal references.

This limited guard does not certify grammar or the rest of the meaning.
Pronoun case changes remain possible, for example me -> I.
"""

from difflib import SequenceMatcher
import re


_REFERENCE_GROUPS = {
    'first_singular': 'i me my mine myself',
    'first_plural': 'we us our ours ourselves',
    'second': 'you your yours yourself yourselves',
    'third_male': 'he him his himself',
    'third_female': 'she her hers herself',
    'third_neutral': 'it its itself',
    'third_plural': 'they them their theirs themselves',
}
_REFERENCE_WORDS = {
    word: group
    for group, words in _REFERENCE_GROUPS.items()
    for word in words.split()
}


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?",
                      text.casefold().replace('\u2019', "'"))


def _references(words: list[str]) -> tuple[str, ...]:
    stems = (word.split("'")[0] for word in words)
    return tuple(_REFERENCE_WORDS[stem] for stem in stems
                 if stem in _REFERENCE_WORDS)


def changes_personal_references(original: str, proposed: str) -> bool:
    """Check reference substitutions within aligned changed text.

    Insertions and deletions alone are inconclusive: valid grammar repairs
    can add a missing object or remove a repeated subject. This deliberately
    limited word alignment cannot establish semantic roles in every rewrite.
    """
    before, after = _words(original), _words(proposed)
    matcher = SequenceMatcher(None, before, after, autojunk=False)
    for action, start, end, new_start, new_end in matcher.get_opcodes():
        if action != 'replace':
            continue
        old_references = _references(before[start:end])
        new_references = _references(after[new_start:new_end])
        if (old_references and new_references
                and old_references != new_references):
            return True
    return False
