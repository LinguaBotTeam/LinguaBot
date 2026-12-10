"""Единый контракт языка обучения: поле ``language`` со значениями ru, en, es."""

from typing import Literal, get_args

LanguageCode = Literal["ru", "en", "es"]

DEFAULT_LANGUAGE: LanguageCode = "en"

SUPPORTED_LANGUAGES: tuple[str, ...] = get_args(LanguageCode)
