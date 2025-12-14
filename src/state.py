"""State definition for the Document Committee workflow."""
from typing import TypedDict, Optional


class DocumentState(TypedDict):
    """State that flows through the LangGraph workflow."""
    original_content: str
    current_draft: str
    critique: Optional[str]  # Legacy - kept for compatibility
    score: Optional[int]  # Legacy - kept for compatibility
    revision_count: int
    quiet: bool  # Suppress streaming output
    
    # Specialist critic feedback
    vc_critique: Optional[str]
    vc_score: Optional[int]
    lf_critique: Optional[str]
    lf_score: Optional[int]
    pm_critique: Optional[str]
    pm_score: Optional[int]
    swe_critique: Optional[str]
    swe_score: Optional[int]
    
    # Synthesized committee feedback
    synthesized_feedback: Optional[str]



