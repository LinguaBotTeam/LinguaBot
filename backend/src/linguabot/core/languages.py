"""Единый контракт языка обучения: поле ``language`` со значениями ru, en, es."""

from typing import Final, Literal, get_args

LanguageCode = Literal["ru", "en", "es"]
Language = LanguageCode

DEFAULT_LANGUAGE: Final[LanguageCode] = "en"

SUPPORTED_LANGUAGES: tuple[str, ...] = get_args(LanguageCode)
