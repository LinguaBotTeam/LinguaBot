"""Банк грамматических упражнений по трём уровням сложности для ru, en и es.

Один формат: выбрать верный вариант из четырёх. Правильный ответ и
объяснение хранятся на сервере и не отдаются до проверки ответа.
Идентификаторы упражнений уникальны для всех языков.
"""

DIFFICULTIES = ("beginner", "intermediate", "advanced")

ENGLISH_EXERCISES: dict[str, list[dict]] = {
    "beginner": [
        {
            "id": 101,
            "topic": "Present Simple",
            "prompt": "She ___ to work by bus every day.",
            "options": [
                {"id": 1, "text": "go"},
                {"id": 2, "text": "goes"},
                {"id": 3, "text": "going"},
                {"id": 4, "text": "gone"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "В Present Simple после he/she/it к глаголу добавляется -s: "
                "she goes to work."
            ),
        },
        {
            "id": 102,
            "topic": "Past Simple",
            "prompt": "Yesterday we ___ to the cinema.",
            "options": [
                {"id": 1, "text": "go"},
                {"id": 2, "text": "goes"},
                {"id": 3, "text": "went"},
                {"id": 4, "text": "gone"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "Слово yesterday указывает на Past Simple, поэтому нужна "
                "форма went."
            ),
        },
        {
            "id": 103,
            "topic": "Артикль a/an",
            "prompt": "I have ___ apple every morning.",
            "options": [
                {"id": 1, "text": "a"},
                {"id": 2, "text": "an"},
                {"id": 3, "text": "the"},
                {"id": 4, "text": "—"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Перед словом, которое начинается с гласного звука, "
                "употребляется an: an apple."
            ),
        },
    ],
    "intermediate": [
        {
            "id": 201,
            "topic": "Present Perfect",
            "prompt": "I ___ in this city since 2019.",
            "options": [
                {"id": 1, "text": "live"},
                {"id": 2, "text": "lived"},
                {"id": 3, "text": "have lived"},
                {"id": 4, "text": "am living"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "С since описывается период до настоящего момента, поэтому "
                "нужен Present Perfect: I have lived."
            ),
        },
        {
            "id": 202,
            "topic": "First Conditional",
            "prompt": "If it ___ tomorrow, we will stay at home.",
            "options": [
                {"id": 1, "text": "rains"},
                {"id": 2, "text": "will rain"},
                {"id": 3, "text": "would rain"},
                {"id": 4, "text": "rained"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "В условном предложении первого типа после if используется "
                "Present Simple, а will — только в главной части."
            ),
        },
        {
            "id": 203,
            "topic": "Степени сравнения",
            "prompt": "This task is ___ than the previous one.",
            "options": [
                {"id": 1, "text": "more difficult"},
                {"id": 2, "text": "difficultest"},
                {"id": 3, "text": "the most difficult"},
                {"id": 4, "text": "most difficult"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "Многосложные прилагательные образуют сравнение через "
                "more + прилагательное + than: more difficult than."
            ),
        },
    ],
    "advanced": [
        {
            "id": 301,
            "topic": "Past Perfect",
            "prompt": "By the time we arrived, the film ___.",
            "options": [
                {"id": 1, "text": "already started"},
                {"id": 2, "text": "has already started"},
                {"id": 3, "text": "had already started"},
                {"id": 4, "text": "was already starting"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "Past Perfect обозначает действие, завершившееся до другого "
                "действия в прошлом: the film had already started before we "
                "arrived."
            ),
        },
        {
            "id": 302,
            "topic": "Passive after modal",
            "prompt": "The report must ___ by Friday, no exceptions.",
            "options": [
                {"id": 1, "text": "be submitted"},
                {"id": 2, "text": "submit"},
                {"id": 3, "text": "be submitting"},
                {"id": 4, "text": "have submitted"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "После модального must пассив образуется как must be + "
                "Past Participle: must be submitted."
            ),
        },
        {
            "id": 303,
            "topic": "Third Conditional",
            "prompt": "Had I known about the delay, I ___ earlier.",
            "options": [
                {"id": 1, "text": "would leave"},
                {"id": 2, "text": "would have left"},
                {"id": 3, "text": "had left"},
                {"id": 4, "text": "will leave"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Конструкция Had I known — инверсия третьего условного: "
                "в главной части будет would have left."
            ),
        },
    ],
}

RUSSIAN_EXERCISES: dict[str, list[dict]] = {
    "beginner": [
        {
            "id": 401,
            "topic": "Род прилагательного",
            "prompt": "Это ___ книга.",
            "options": [
                {"id": 1, "text": "новый"},
                {"id": 2, "text": "новая"},
                {"id": 3, "text": "новое"},
                {"id": 4, "text": "новые"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Слово «книга» женского рода, поэтому прилагательное "
                "принимает форму «новая»."
            ),
        },
        {
            "id": 402,
            "topic": "Прошедшее время",
            "prompt": "Вчера мы ___ в театр и после спектакля вернулись домой.",
            "options": [
                {"id": 1, "text": "идём"},
                {"id": 2, "text": "идти"},
                {"id": 3, "text": "ходили"},
                {"id": 4, "text": "пойдём"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "«Вчера» требует прошедшего времени, а «ходили» обозначает "
                "законченный поход в театр: мы были там и вернулись."
            ),
        },
    ],
    "intermediate": [
        {
            "id": 501,
            "topic": "Вид глагола",
            "prompt": "Вчера я ___ эту книгу за два часа.",
            "options": [
                {"id": 1, "text": "читал"},
                {"id": 2, "text": "прочитал"},
                {"id": 3, "text": "читаю"},
                {"id": 4, "text": "прочитаю"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Результат и ограниченное время («за два часа») требуют "
                "совершенного вида: прочитал."
            ),
        },
        {
            "id": 502,
            "topic": "Падеж после предлога",
            "prompt": "Он живёт ___ Москве.",
            "options": [
                {"id": 1, "text": "в"},
                {"id": 2, "text": "на"},
                {"id": 3, "text": "из"},
                {"id": 4, "text": "к"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "Город как место жительства вводится предлогом «в» с "
                "предложным падежом: живёт в Москве."
            ),
        },
    ],
    "advanced": [
        {
            "id": 601,
            "topic": "Деепричастие",
            "prompt": "___ всё задание, студент вышел из аудитории.",
            "options": [
                {"id": 1, "text": "Выполнив"},
                {"id": 2, "text": "Выполняя"},
                {"id": 3, "text": "Выполненный"},
                {"id": 4, "text": "Выполнить"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "Действие уже завершено до выхода, поэтому нужно деепричастие "
                "совершенного вида: выполнив."
            ),
        },
        {
            "id": 602,
            "topic": "Страдательный залог",
            "prompt": "Дом ___ архитектором в 1990 году.",
            "options": [
                {"id": 1, "text": "был построен"},
                {"id": 2, "text": "построил"},
                {"id": 3, "text": "построили"},
                {"id": 4, "text": "строится"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "Подлежащее «дом» не действует само, поэтому используется "
                "страдательная конструкция: был построен архитектором."
            ),
        },
    ],
}

SPANISH_EXERCISES: dict[str, list[dict]] = {
    "beginner": [
        {
            "id": 701,
            "topic": "Presente de indicativo",
            "prompt": "Ella ___ un libro cada noche.",
            "options": [
                {"id": 1, "text": "leer"},
                {"id": 2, "text": "lee"},
                {"id": 3, "text": "leen"},
                {"id": 4, "text": "leyó"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Para ella en presente de indicativo la terminación es -e: "
                "ella lee."
            ),
        },
        {
            "id": 702,
            "topic": "Género del adjetivo",
            "prompt": "Este es un coche ___.",
            "options": [
                {"id": 1, "text": "nueva"},
                {"id": 2, "text": "nuevo"},
                {"id": 3, "text": "nuevas"},
                {"id": 4, "text": "nuevos"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "«Coche» es masculino singular, por eso el adjetivo es "
                "«nuevo»."
            ),
        },
    ],
    "intermediate": [
        {
            "id": 801,
            "topic": "Pretérito perfecto",
            "prompt": "Completa en pretérito perfecto compuesto: Yo ___ en esta ciudad desde 2019.",
            "options": [
                {"id": 1, "text": "vivo"},
                {"id": 2, "text": "viví"},
                {"id": 3, "text": "he vivido"},
                {"id": 4, "text": "estoy viviendo"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "El perfecto compuesto se forma con haber y participio. Aquí "
                "usamos he + vivido."
            ),
        },
        {
            "id": 802,
            "topic": "Primer condicional",
            "prompt": "Si mañana ___, nos quedaremos en casa.",
            "options": [
                {"id": 1, "text": "llueve"},
                {"id": 2, "text": "lloverá"},
                {"id": 3, "text": "lloviera"},
                {"id": 4, "text": "llovió"},
            ],
            "correct_option_id": 1,
            "explanation": (
                "Tras «si» en el primer condicional se usa el presente de "
                "indicativo, y el futuro queda en la parte principal."
            ),
        },
    ],
    "advanced": [
        {
            "id": 901,
            "topic": "Pretérito pluscuamperfecto",
            "prompt": "Cuando llegamos, la película ya ___.",
            "options": [
                {"id": 1, "text": "empezó"},
                {"id": 2, "text": "ha empezado"},
                {"id": 3, "text": "había empezado"},
                {"id": 4, "text": "empezaba"},
            ],
            "correct_option_id": 3,
            "explanation": (
                "La película empezó antes de nuestra llegada, es decir, antes "
                "de otro pasado: había empezado."
            ),
        },
        {
            "id": 902,
            "topic": "Pasiva con modal",
            "prompt": "En voz pasiva: El informe debe ___ antes del viernes.",
            "options": [
                {"id": 1, "text": "entregar"},
                {"id": 2, "text": "ser entregado"},
                {"id": 3, "text": "ser entregando"},
                {"id": 4, "text": "haber entregado"},
            ],
            "correct_option_id": 2,
            "explanation": (
                "Con «debe» la pasiva se forma con ser + participio: debe ser "
                "entregado."
            ),
        },
    ],
}

EXERCISES: dict[str, dict[str, list[dict]]] = {
    "ru": RUSSIAN_EXERCISES,
    "en": ENGLISH_EXERCISES,
    "es": SPANISH_EXERCISES,
}

EXERCISES_BY_ID: dict[int, dict] = {
    exercise["id"]: {
        **exercise,
        "difficulty": difficulty,
        "language": language,
    }
    for language, bank in EXERCISES.items()
    for difficulty, items in bank.items()
    for exercise in items
}
