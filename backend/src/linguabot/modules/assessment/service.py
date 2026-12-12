"""Бизнес-логика теста уровня."""

from sqlalchemy.ext.asyncio import AsyncSession

from linguabot.core.languages import DEFAULT_LANGUAGE, LanguageCode
from linguabot.modules.assessment.models import TestResult
from linguabot.modules.assessment.questions import (
    question_bank,
    questions_by_id,
)
from linguabot.modules.assessment.repository import TestResultRepository
from linguabot.modules.assessment.schemas import (
    QuestionRead,
    QuestionsResponse,
    SubmitTestRequest,
)
from linguabot.modules.users.models import User

# Пороги уровня по доле правильных ответов (5 заданий → A1..C2).
LEVEL_THRESHOLDS: list[tuple[float, str, str]] = [
    (0.0, "beginner", "A1"),
    (0.2, "beginner", "A2"),
    (0.4, "intermediate", "B1"),
    (0.6, "intermediate", "B2"),
    (0.8, "advanced", "C1"),
    (1.0, "advanced", "C2"),
]


EXPLANATIONS = {
    "en": [
        "В Present Simple с she глагол go получает окончание -es.",
        "Занятия начались в прошлом и продолжаются сейчас. Подходит Present Perfect.",
        "В условии о воображаемой ситуации после if ставим Past Simple.",
        "Событие завершилось до другого момента в прошлом. Нужен Past Perfect.",
        "После Rarely в начале предложения вспомогательный глагол стоит перед подлежащим.",
    ],
    "ru": [
        "Книга женского рода. Местоимение согласуется с ней в роде и числе.",
        "Действие ещё длится, поэтому нужен глагол несовершенного вида в настоящем времени.",
        "Звонил сам человек. В придаточном предложении который стоит в именительном падеже.",
        "Держать себя в руках означает сохранять спокойствие. Сейчас указывает на настоящее время.",
        "Нехотя означает без желания. Это согласуется с внутренним несогласием героя.",
    ],
    "es": [
        "Para indicar la ocupación usamos ser. Con yo se dice soy.",
        "Para expresar una intención usamos pensar seguido de infinitivo.",
        "Es importante que exige subjuntivo. Para tú la forma es llegues.",
        "Quedar a la espera de es una fórmula de cortesía en cartas formales.",
        "Aunque introduce un contraste entre lo que sabía y lo que admitía.",
    ],
}


class InvalidAnswersError(Exception):
    """Ответы не соответствуют банку вопросов выбранного языка."""


def get_questions(
    language: LanguageCode = DEFAULT_LANGUAGE,
) -> QuestionsResponse:
    return QuestionsResponse(
        language=language,
        questions=[
            QuestionRead(
                id=question["id"],
                text=question["text"],
                options=question["options"],
            )
            for question in question_bank(language)
        ],
    )


def resolve_level(correct_count: int, total: int) -> tuple[str, str]:
    ratio = correct_count / total if total else 0.0
    for threshold, level, cefr in LEVEL_THRESHOLDS:
        if ratio <= threshold:
            return level, cefr
    return "advanced", "C2"


async def submit_test(
    session: AsyncSession, user: User, data: SubmitTestRequest
) -> TestResult:
    bank = question_bank(data.language)
    bank_by_id = questions_by_id(data.language)
    given: dict[int, int] = {}
    for answer in data.answers:
        question = bank_by_id.get(answer.question_id)
        if question is None:
            raise InvalidAnswersError
        if answer.question_id in given:
            raise InvalidAnswersError
        option_ids = {option["id"] for option in question["options"]}
        if answer.option_id not in option_ids:
            raise InvalidAnswersError
        given[answer.question_id] = answer.option_id

    if set(given) != set(bank_by_id):
        raise InvalidAnswersError

    question_results = []
    correct_count = 0
    for question in bank:
        is_correct = given[question["id"]] == question["correct_option_id"]
        correct_count += int(is_correct)
        question_results.append(
            {
                "question_id": question["id"],
                "correct": is_correct,
                "explanation": EXPLANATIONS[data.language][question["id"] - 1],
                "correct_option_id": question["correct_option_id"],
            }
        )

    score = round(correct_count * 100 / len(bank))
    level, cefr = resolve_level(correct_count, len(bank))

    return await TestResultRepository(session).create(
        user_id=user.id,
        language=data.language,
        score=score,
        level=level,
        cefr=cefr,
        details={"language": data.language, "questions": question_results},
    )


async def get_latest_result(
    session: AsyncSession,
    user: User,
    language: LanguageCode = DEFAULT_LANGUAGE,
) -> TestResult | None:
    return await TestResultRepository(session).get_latest_by_user(
        user.id, language=language
    )
