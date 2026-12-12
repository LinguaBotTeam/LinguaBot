"""Бизнес-логика адаптивных упражнений."""

from sqlalchemy.ext.asyncio import AsyncSession

from linguabot.core.languages import DEFAULT_LANGUAGE, LanguageCode
from linguabot.modules.assessment.repository import TestResultRepository
from .generator import CATALOG, Kind
from .progress import history, lesson, local_day
from linguabot.modules.exercises.schemas import (
    AnswerFeedback,
    ExerciseRead,
    OptionRead,
)
from linguabot.modules.users.models import User

DEFAULT_DIFFICULTY = "beginner"

LEVEL_TO_DIFFICULTY: dict[str, str] = {
    "beginner": "beginner",
    "intermediate": "intermediate",
    "advanced": "advanced",
}


class ExerciseNotFoundError(Exception):
    """Упражнение с указанным ID отсутствует."""


class InvalidOptionError(Exception):
    """Выбранный вариант не принадлежит упражнению."""


def difficulty_from_level(level: str | None) -> str:
    if level in LEVEL_TO_DIFFICULTY:
        return LEVEL_TO_DIFFICULTY[level]
    return DEFAULT_DIFFICULTY


async def resolve_difficulty(
    session: AsyncSession, user: User, language: LanguageCode = DEFAULT_LANGUAGE
) -> tuple[str, str]:
    """Сложность по последнему тесту именно выбранного языка."""
    latest = await TestResultRepository(session).get_latest_by_user(
        user.id, language=language
    )
    if latest is None:
        return DEFAULT_DIFFICULTY, "default"
    return difficulty_from_level(latest.level), "test"


async def next_exercise(
    session: AsyncSession,
    user: User,
    exclude: set[int],
    language: LanguageCode = DEFAULT_LANGUAGE,
    kind: Kind = "grammar",
    offset: int = 0,
    focus: int | None = None,
) -> ExerciseRead:
    difficulty, source = await resolve_difficulty(session, user, language)
    attempts = await history(session, user.id, language)
    queue = lesson(language, difficulty, kind, attempts, local_day(offset), exclude)
    exercise = next((item for item in queue if item["id"] == focus), queue[0] if queue else None)
    if exercise is None:
        raise ExerciseNotFoundError
    return ExerciseRead(
        id=exercise["id"],
        kind=kind,
        audio_text=exercise["example"] if kind == "listening" else None,
        language=language,
        difficulty=difficulty,
        level_source=source,
        topic=exercise["topic"],
        prompt=exercise["prompt"],
        options=[OptionRead(**option) for option in exercise["options"]],
    )


def check_answer(exercise_id: int, option_id: int) -> AnswerFeedback:
    exercise = CATALOG.get(exercise_id)
    if exercise is None:
        raise ExerciseNotFoundError
    option_ids = {option["id"] for option in exercise["options"]}
    if option_id not in option_ids:
        raise InvalidOptionError
    correct_option_id = exercise["correct_option_id"]
    correct_option = next(
        option
        for option in exercise["options"]
        if option["id"] == correct_option_id
    )
    return AnswerFeedback(
        exercise_id=exercise_id,
        difficulty=exercise["difficulty"],
        selected_option_id=option_id,
        correct=option_id == correct_option_id,
        correct_option_id=correct_option_id,
        correct_text=correct_option["text"],
        explanation=exercise["explanation"],
    )
