"""Synthetic proposals must preserve who the learner is talking about."""

import pytest

from linguabot.ai.feedback import build_correction


@pytest.mark.parametrize('original,proposed', [
    ('Where do I live?', 'Where do you live?'),
    ('My brother works here.', 'Your brother works here.'),
    ('I is hungry.', 'You are hungry.'),
    ('We needs a ticket.', 'I need a ticket.'),
    ('I gave you the book.', 'You gave me the book.'),
])
def test_changed_personal_references_are_not_presented_as_corrections(
        original, proposed):
    assert build_correction(original, proposed) is None


@pytest.mark.parametrize('original,proposed', [
    ('I is hungry.', 'I am hungry.'),
    ('Me has a question.', 'I have a question.'),
    ('She work here.', 'She works here.'),
    ('You is ready.', 'You are ready.'),
    ('Am tired.', 'I am tired.'),
    ('These bags is heavy.', 'These bags are heavy.'),
    ('I likes.', 'I like it.'),
])
def test_genuine_grammar_changes_preserving_references_still_reach_feedback(
        original, proposed):
    result = build_correction(original, proposed)
    assert result is not None
    assert proposed in result
