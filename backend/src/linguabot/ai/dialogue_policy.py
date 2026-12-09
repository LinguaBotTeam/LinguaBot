"""Conservative turn hints computed from the current learner message."""

import re


_FINAL_GOODBYE = re.compile(
    r'(?:^|[.!;,]\s*)(?:good\s?bye|bye)'
    r'(?:\s+for\s+now)?[!.]*\s*$',
    re.IGNORECASE,
)


def is_explicit_goodbye(content: str) -> bool:
    """Recognize a standalone final farewell, not a quoted vocabulary item."""
    return _FINAL_GOODBYE.search(content.strip()) is not None
