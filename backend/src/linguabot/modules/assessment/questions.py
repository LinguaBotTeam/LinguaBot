"""Фиксированные банки вопросов теста уровня для ru, en и es.

Правильные ответы хранятся здесь и не отдаются клиенту до отправки теста.
Идентификаторы вопросов уникальны внутри банка своего языка.
"""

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
        "text": "Yesterday I ___ a very interesting book.",
        "options": [
            {"id": 1, "text": "read"},
            {"id": 2, "text": "reads"},
            {"id": 3, "text": "was reading"},
            {"id": 4, "text": "have read"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 3,
        "text": "If it ___ tomorrow, we will stay at home.",
        "options": [
            {"id": 1, "text": "rains"},
            {"id": 2, "text": "will rain"},
            {"id": 3, "text": "would rain"},
            {"id": 4, "text": "rained"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 4,
        "text": "By the time we arrived, the film ___.",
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
        "text": "The report must ___ by Friday, no exceptions.",
        "options": [
            {"id": 1, "text": "be submitted"},
            {"id": 2, "text": "submit"},
            {"id": 3, "text": "be submitting"},
            {"id": 4, "text": "have submitted"},
        ],
        "correct_option_id": 1,
    },
]

RUSSIAN_QUESTIONS: list[dict] = [
    {
        "id": 1,
        "text": "Вчера мы ___ в кино.",
        "options": [
            {"id": 1, "text": "идём"},
            {"id": 2, "text": "идти"},
            {"id": 3, "text": "ходили"},
            {"id": 4, "text": "пойдём"},
        ],
        "correct_option_id": 3,
    },
    {
        "id": 2,
        "text": "Она ___ книгу каждый вечер.",
        "options": [
            {"id": 1, "text": "читать"},
            {"id": 2, "text": "читает"},
            {"id": 3, "text": "читают"},
            {"id": 4, "text": "читала"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 3,
        "text": "Я живу в Москве ___ 2019 года.",
        "options": [
            {"id": 1, "text": "с"},
            {"id": 2, "text": "на"},
            {"id": 3, "text": "по"},
            {"id": 4, "text": "через"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 4,
        "text": "Если завтра ___ дождь, мы останемся дома.",
        "options": [
            {"id": 1, "text": "пойдёт"},
            {"id": 2, "text": "шёл"},
            {"id": 3, "text": "шли"},
            {"id": 4, "text": "идти"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 5,
        "text": "Этот дом ___ в 1990 году.",
        "options": [
            {"id": 1, "text": "был построен"},
            {"id": 2, "text": "построил"},
            {"id": 3, "text": "построили"},
            {"id": 4, "text": "строится"},
        ],
        "correct_option_id": 1,
    },
]

SPANISH_QUESTIONS: list[dict] = [
    {
        "id": 1,
        "text": "Ayer ___ al cine con mis amigos.",
        "options": [
            {"id": 1, "text": "voy"},
            {"id": 2, "text": "fui"},
            {"id": 3, "text": "iré"},
            {"id": 4, "text": "iba"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 2,
        "text": "Ella ___ un libro cada noche.",
        "options": [
            {"id": 1, "text": "leer"},
            {"id": 2, "text": "lee"},
            {"id": 3, "text": "leen"},
            {"id": 4, "text": "leyó"},
        ],
        "correct_option_id": 2,
    },
    {
        "id": 3,
        "text": "Vivo en Madrid ___ 2019.",
        "options": [
            {"id": 1, "text": "desde"},
            {"id": 2, "text": "hace"},
            {"id": 3, "text": "por"},
            {"id": 4, "text": "en"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 4,
        "text": "Si mañana ___, nos quedaremos en casa.",
        "options": [
            {"id": 1, "text": "llueve"},
            {"id": 2, "text": "lloverá"},
            {"id": 3, "text": "lloviera"},
            {"id": 4, "text": "llovió"},
        ],
        "correct_option_id": 1,
    },
    {
        "id": 5,
        "text": "La casa ___ en 1990.",
        "options": [
            {"id": 1, "text": "fue construida"},
            {"id": 2, "text": "construyó"},
            {"id": 3, "text": "construyen"},
            {"id": 4, "text": "construía"},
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
