"""Reject proposals that replace the learner's personal references.

This limited guard does not certify grammar or the rest of the meaning.
Pronoun case changes remain possible, for example me -> I.
"""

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


def _references(text: str) -> tuple[str, ...]:
    words = re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)?", text)
    stems = (word.casefold().replace('\u2019', "'").split("'")[0]
             for word in words)
    return tuple(_REFERENCE_WORDS[stem] for stem in stems
                 if stem in _REFERENCE_WORDS)


def changes_personal_references(original: str, proposed: str) -> bool:
    """Preserve existing references; allow adding a missing subject.

    A different sequence also catches I ... you -> you ... me. With no
    original reference, this guard cannot establish who a new subject is.
    """
    proposed_references = iter(_references(proposed))
    return not all(
        any(candidate == reference for candidate in proposed_references)
        for reference in _references(original)
    )
