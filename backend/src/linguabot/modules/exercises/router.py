"""Маршруты адаптивных упражнений."""

from fastapi import APIRouter, Query

from .generator import CATALOG, Kind
from .models import Attempt
from .progress import plan

from linguabot.core.errors import APIError
from linguabot.core.languages import DEFAULT_LANGUAGE, LanguageCode
from linguabot.modules.auth.dependencies import CurrentUser, SessionDep
from linguabot.modules.exercises import service
from linguabot.modules.exercises.schemas import (
    AnswerFeedback,
    ExerciseRead,
    SubmitAnswerRequest,
)

router = APIRouter()


def parse_exclude(raw: str) -> set[int]:
    excluded: set[int] = set()
    for token in raw.split(","):
        token = token.strip()
        if len(token) <= 9 and token.isdecimal():
            excluded.add(int(token))
    return excluded


@router.get(
    "/next",
    response_model=ExerciseRead,
    summary="Следующее упражнение по сложности теста",
)
async def next_exercise(
    current_user: CurrentUser,
    session: SessionDep,
    exclude: str = Query("", max_length=1024),
    kind: Kind = "grammar",
    offset: int = Query(0, ge=-720, le=840),
    focus: int | None = None,
    language: LanguageCode = DEFAULT_LANGUAGE,
) -> ExerciseRead:
    """Сложность берётся из последнего результата теста выбранного языка."""
    try:
        return await service.next_exercise(
            session, current_user, parse_exclude(exclude), language, kind, offset, focus
        )
    except service.ExerciseNotFoundError:
        raise APIError(
            status_code=404,
            code="exercise_not_found",
            message="Упражнения для этого уровня не найдены",
        ) from None


@router.post(
    "/{exercise_id}/answer",
    response_model=AnswerFeedback,
    summary="Проверка ответа с мгновенной обратной связью",
)
async def submit_answer(
    exercise_id: int,
    data: SubmitAnswerRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> AnswerFeedback:
    """Возвращает результат проверки и объяснение ошибки."""
    try:
        feedback = service.check_answer(exercise_id, data.option_id)
        session.add(Attempt(user_id=current_user.id, exercise_id=exercise_id,
                            language=CATALOG[exercise_id]["language"],
                            seconds=data.seconds, correct=feedback.correct))
        await session.commit()
        return feedback
    except service.ExerciseNotFoundError:
        raise APIError(
            status_code=404,
            code="exercise_not_found",
            message="Упражнение не найдено",
        ) from None
    except service.InvalidOptionError:
        raise APIError(
            status_code=422,
            code="invalid_option",
            message="Выбранный вариант не относится к этому упражнению",
            field="option_id",
        ) from None


@router.get("/progress", summary="План и прогресс для одного языка")
async def progress(
    current_user: CurrentUser, session: SessionDep,
    language: LanguageCode = DEFAULT_LANGUAGE,
    offset: int = Query(0, ge=-720, le=840),
):
    return await plan(session, current_user, language, offset)
