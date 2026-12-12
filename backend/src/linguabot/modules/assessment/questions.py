"""Фиксированные банки вопросов теста уровня для ru, en и es.

Правильные ответы хранятся здесь и не отдаются клиенту до отправки теста.
Идентификаторы вопросов уникальны внутри банка своего языка.
"""

RUSSIAN_QUESTIONS: list[dict] = [
    {
        "id": 1,
        "text": "Это ___ книга.",
        "options": [
            {"id": 1, "text": "мой"},
            {"id": 2, "text": "моя"},
            {"id": 3, "text": "моё"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 2,
        "text": "Она ___ эту книгу уже неделю.",
        "options": [
            {"id": 1, "text": "читает"},
            {"id": 2, "text": "прочитала"},
            {"id": 3, "text": "прочитает"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 3,
        "text": "Это человек, ___ вчера звонил.",
        "options": [
            {"id": 1, "text": "который"},
            {"id": 2, "text": "которого"},
            {"id": 3, "text": "которому"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 4,
        "text": "Сейчас он ___ себя в руках.",
        "options": [
            {"id": 1, "text": "держит"},
            {"id": 2, "text": "держится"},
            {"id": 3, "text": "держал"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 5,
        "text": "Он ___ согласился, хотя в душе был против.",
        "options": [
            {"id": 1, "text": "нехотя"},
            {"id": 2, "text": "охотно"},
            {"id": 3, "text": "сразу"},
        ],
        "correct_option_id": 1,
    },
]

ENGLISH_QUESTIONS: list[dict] = [
    {
        "id": 1,
        "text": "She ___ to work by bus every day.",
        "options": [
            {"id": 1, "text": "go"},
            {"id": 2, "text": "goes"},
            {"id": 3, "text": "going"},
            {"id": 4, "text": "gone"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 2,
        "text": "I ___ English for three years now.",
        "options": [
            {"id": 1, "text": "study"},
            {"id": 2, "text": "studied"},
            {"id": 3, "text": "have studied"},
            {"id": 4, "text": "am study"},
        ],
        "correct_option_id": 3,
    },
    {
        "id": 3,
        "text": "If I ___ more time, I would travel more.",
        "options": [
            {"id": 1, "text": "have"},
            {"id": 2, "text": "had"},
            {"id": 3, "text": "will have"},
            {"id": 4, "text": "having"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 4,
        "text": "By the time we arrived, the meeting ___.",
        "options": [
            {"id": 1, "text": "already started"},
            {"id": 2, "text": "has already started"},
            {"id": 3, "text": "had already started"},
            {"id": 4, "text": "was already starting"},
        ],
        "correct_option_id": 3,
    },
    {
        "id": 5,
        "text": "Rarely ___ such a clear explanation.",
        "options": [
            {"id": 1, "text": "I have heard"},
            {"id": 2, "text": "have I heard"},
            {"id": 3, "text": "I heard"},
            {"id": 4, "text": "did I heard"},
        ],
        "correct_option_id": 2,
    },
]

SPANISH_QUESTIONS: list[dict] = [
    {
        "id": 1,
        "text": "Yo ___ estudiante.",
        "options": [
            {"id": 1, "text": "soy"},
            {"id": 2, "text": "estoy"},
            {"id": 3, "text": "ser"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 2,
        "text": "Pienso ___ mañana.",
        "options": [
            {"id": 1, "text": "ir"},
            {"id": 2, "text": "voy"},
            {"id": 3, "text": "iré"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 3,
        "text": "Es importante que tú ___ temprano.",
        "options": [
            {"id": 1, "text": "llegas"},
            {"id": 2, "text": "llegues"},
            {"id": 3, "text": "llegarás"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 4,
        "text": "En una carta formal: «Quedo a la ___ de su respuesta».",
        "options": [
            {"id": 1, "text": "espera"},
            {"id": 2, "text": "esperanza"},
            {"id": 3, "text": "esperando"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 5,
        "text": "___ sabía que tenía razón, no lo admitía.",
        "options": [
            {"id": 1, "text": "Aunque"},
            {"id": 2, "text": "A pesar de"},
            {"id": 3, "text": "Sin embargo"},
        ],
        "correct_option_id": 1,
    },
]

QUESTION_BANKS: dict[str, list[dict]] = {
    "ru": RUSSIAN_QUESTIONS,
    "en": ENGLISH_QUESTIONS,
    "es": SPANISH_QUESTIONS,
}


class UnsupportedLanguageError(Exception):
    """Для языка нет банка вопросов."""


def question_bank(language: str) -> list[dict]:
    try:
        return QUESTION_BANKS[language]
    except KeyError:
        raise UnsupportedLanguageError(language) from None


def questions_by_id(language: str) -> dict[int, dict]:
    return {question["id"]: question for question in question_bank(language)}
