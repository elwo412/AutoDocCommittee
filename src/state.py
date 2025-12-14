"""State definition for the Document Committee workflow."""
from typing import TypedDict, Optional


class DocumentState(TypedDict):
    """State that flows through the LangGraph workflow."""
    original_content: str
    current_draft: str
    critique: Optional[str]
    score: Optional[int]
    revision_count: int
    quiet: bool  # Suppress streaming output


