"""Closing intent is explicit, rather than a mention of the word goodbye."""

import pytest


@pytest.mark.parametrize('content', [
    'Goodbye!',
    'Thanks, bye!',
    'No, thank you. Goodbye.',
    'I cannot come. Good bye!',
    'Maybe another day; bye for now!',
    '  BYE!  ',
])
def test_standalone_final_goodbye_closes_the_turn(content):
    from linguabot.ai.dialogue_policy import is_explicit_goodbye

    assert is_explicit_goodbye(content)


@pytest.mark.parametrize('content', [
    'How do I say goodbye?',
    'What does goodbye mean?',
    'The word is goodbye.',
    'I said goodbye yesterday.',
    'Goodbye! What time is it?',
    'Maybe another weekend.',
    '',
])
def test_a_question_or_mention_does_not_close_the_turn(content):
    from linguabot.ai.dialogue_policy import is_explicit_goodbye

    assert not is_explicit_goodbye(content)
