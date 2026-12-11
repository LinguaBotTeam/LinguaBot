"""Language codes used by the learning API."""

from typing import Final, Literal


Language = Literal["ru", "en", "es"]
DEFAULT_LANGUAGE: Final[Language] = "en"
