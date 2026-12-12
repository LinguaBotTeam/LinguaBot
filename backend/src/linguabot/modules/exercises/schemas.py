"""Pydantic-схемы грамматических упражнений."""

from pydantic import BaseModel, Field


class OptionRead(BaseModel):
    id: int
    text: str


class ExerciseRead(BaseModel):
    kind: str
    audio_text: str | None = None
    id: int
    language: str
    difficulty: str
    level_source: str
    topic: str
    prompt: str
    options: list[OptionRead]


class SubmitAnswerRequest(BaseModel):
    option_id: int
    seconds: int = Field(default=0, ge=0, le=600)


class AnswerFeedback(BaseModel):
    exercise_id: int
    difficulty: str
    selected_option_id: int
    correct: bool
    correct_option_id: int
    correct_text: str
    explanation: str
