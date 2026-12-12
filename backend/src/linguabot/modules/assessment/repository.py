"""Доступ к данным результатов теста."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from linguabot.core.languages import Language
from linguabot.modules.assessment.models import TestResult


class TestResultRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        user_id: int,
        language: str,
        score: int,
        level: str,
        cefr: str | None,
        details: dict,
    ) -> TestResult:
        result = TestResult(
            user_id=user_id,
            language=language,
            score=score,
            level=level,
            cefr=cefr,
            details=details,
        )
        self.session.add(result)
        await self.session.commit()
        await self.session.refresh(result)
        return result

    async def get_latest_by_user(
        self, user_id: int, language: Language | None = None
    ) -> TestResult | None:
        """Последний результат пользователя, при необходимости только по языку."""
        statement = select(TestResult).where(TestResult.user_id == user_id)
        if language is not None:
            statement = statement.where(TestResult.language == language)
        result = await self.session.execute(
            statement.order_by(TestResult.taken_at.desc(), TestResult.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
