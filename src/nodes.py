"""Node functions for the Writer and Critic agents."""
import os
import re
import sys
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from .state import DocumentState
from .prompts import (
    WRITER_SYSTEM_PROMPT,
    VC_CRITIC_PROMPT,
    LF_CRITIC_PROMPT,
    PM_CRITIC_PROMPT,
    SWE_CRITIC_PROMPT,
    SYNTHESIZER_PROMPT
)

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), 'env', '.env'))


def _validate_api_key() -> str:
    """Validate and return the OpenAI API key."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise ValueError(
            "\n" + "="*60 + "\n"
            "OpenAI API key not configured!\n"
            "="*60 + "\n\n"
            "Please add your API key to src/env/.env:\n"
            "  OPENAI_API_KEY=sk-your-actual-key-here\n\n"
            "Get your key at: https://platform.openai.com/api-keys\n"
            + "="*60
        )
    return api_key


# Initialize the LLM
# Using GPT-5.2 for document refinement work
# Alternative options: "gpt-5.2-pro" (highest quality), "gpt-5.1", "gpt-4o"
MODEL_NAME = "gpt-5.2"

llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=0.7,
    api_key=_validate_api_key()
)


def writer_node(state: DocumentState) -> dict:
    """
    The Writer node generates or refines the document draft.
    
    On first iteration: Polishes the original content.
    On subsequent iterations: Refines based on synthesized committee feedback.
    """
    quiet = state.get('quiet', False)
    
    if state.get('synthesized_feedback'):
        # Refine based on committee's synthesized feedback
        prompt = f"""Here is the current draft:

{state['current_draft']}

The Committee has provided the following synthesized feedback:

{state['synthesized_feedback']}

Please revise the draft to address all the priority feedback points. Maintain the core message while improving quality."""
        status_msg = "[Writer] Refining based on committee feedback..."
    else:
        # First pass - polish the original
        prompt = f"""Here is a document that needs to be polished and refined:

{state['original_content']}

Please improve this document by:
- Enhancing clarity and impact
- Strengthening arguments and logic
- Eliminating fluff and weak language
- Ensuring coherent flow
- Making it more persuasive and strategic

Maintain the core message and intent while elevating the quality."""
        status_msg = "[Writer] Drafting..."
    
    # Show status
    if not quiet:
        print(f"\n{status_msg}", file=sys.stderr)
    
    # Stream the LLM response
    full_response = ""
    messages = [
        SystemMessage(content=WRITER_SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ]
    
    if quiet:
        # Non-streaming mode for scripted usage
        response = llm.invoke(messages)
        full_response = response.content
    else:
        # Streaming mode - show tokens as they arrive
        for chunk in llm.stream(messages):
            if chunk.content:
                print(chunk.content, end="", flush=True, file=sys.stderr)
                full_response += chunk.content
        print("\n", file=sys.stderr)  # New line after streaming
    
    return {
        "current_draft": full_response,
        "revision_count": state['revision_count'] + 1
    }


# ============================================================================
# SPECIALIST CRITIC NODES
# ============================================================================

def vc_critic_node(state: DocumentState) -> dict:
    """
    Venture Capitalist critic - evaluates business viability.
    """
    quiet = state.get('quiet', False)
    
    if not quiet:
        print("\n[VC Critic] Evaluating business viability...", file=sys.stderr, flush=True)
    
    prompt = f"""Please evaluate the following document from a business/investment perspective:

{state['current_draft']}

Assess market opportunity, competitive advantage, scalability, and business model clarity."""
    
    response = llm.invoke([
        SystemMessage(content=VC_CRITIC_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    score = _extract_score(response.content)
    
    if not quiet:
        print(f"[VC Critic] Score: {score}/10", file=sys.stderr)
    
    return {
        "vc_critique": response.content,
        "vc_score": score
    }


def lf_critic_node(state: DocumentState) -> dict:
    """
    Logical Fallacy Expert - evaluates argument quality and reasoning.
    """
    quiet = state.get('quiet', False)
    
    if not quiet:
        print("\n[Logical Fallacy Expert] Evaluating reasoning...", file=sys.stderr, flush=True)
    
    prompt = f"""Please evaluate the following document for logical consistency and argument quality:

{state['current_draft']}

Identify any logical fallacies, unsupported claims, or flawed reasoning."""
    
    response = llm.invoke([
        SystemMessage(content=LF_CRITIC_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    score = _extract_score(response.content)
    
    if not quiet:
        print(f"[Logical Fallacy Expert] Score: {score}/10", file=sys.stderr)
    
    return {
        "lf_critique": response.content,
        "lf_score": score
    }


def pm_critic_node(state: DocumentState) -> dict:
    """
    Product Manager critic - evaluates clarity, user focus, and actionability.
    """
    quiet = state.get('quiet', False)
    
    if not quiet:
        print("\n[PM Critic] Evaluating product clarity...", file=sys.stderr, flush=True)
    
    prompt = f"""Please evaluate the following document from a product management perspective:

{state['current_draft']}

Assess clarity, user value, actionability, prioritization, and measurability."""
    
    response = llm.invoke([
        SystemMessage(content=PM_CRITIC_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    score = _extract_score(response.content)
    
    if not quiet:
        print(f"[PM Critic] Score: {score}/10", file=sys.stderr)
    
    return {
        "pm_critique": response.content,
        "pm_score": score
    }


def swe_critic_node(state: DocumentState) -> dict:
    """
    Principal SWE critic - evaluates technical accuracy and feasibility.
    """
    quiet = state.get('quiet', False)
    
    if not quiet:
        print("\n[Principal SWE] Evaluating technical feasibility...", file=sys.stderr, flush=True)
    
    prompt = f"""Please evaluate the following document from a technical/engineering perspective:

{state['current_draft']}

Assess technical feasibility, implementation accuracy, scalability, and architecture soundness."""
    
    response = llm.invoke([
        SystemMessage(content=SWE_CRITIC_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    score = _extract_score(response.content)
    
    if not quiet:
        print(f"[Principal SWE] Score: {score}/10", file=sys.stderr)
    
    return {
        "swe_critique": response.content,
        "swe_score": score
    }


def synthesizer_node(state: DocumentState) -> dict:
    """
    Synthesizer - aggregates all critics' feedback and provides prioritized guidance.
    """
    quiet = state.get('quiet', False)
    
    if not quiet:
        print("\n[Synthesizer] Aggregating committee feedback...", file=sys.stderr, flush=True)
    
    # Gather all critic feedback
    feedback_summary = f"""
VENTURE CAPITALIST (Score: {state.get('vc_score', 'N/A')}/10):
{state.get('vc_critique', 'No feedback')}

LOGICAL FALLACY EXPERT (Score: {state.get('lf_score', 'N/A')}/10):
{state.get('lf_critique', 'No feedback')}

PRODUCT MANAGER (Score: {state.get('pm_score', 'N/A')}/10):
{state.get('pm_critique', 'No feedback')}

PRINCIPAL SWE (Score: {state.get('swe_score', 'N/A')}/10):
{state.get('swe_critique', 'No feedback')}
"""
    
    prompt = f"""Review the following feedback from 4 specialist critics and synthesize it into prioritized, actionable guidance:

{feedback_summary}

Extract the 3-5 most critical issues and present them in priority order."""
    
    response = llm.invoke([
        SystemMessage(content=SYNTHESIZER_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    # Calculate consensus
    scores = [
        state.get('vc_score', 0),
        state.get('lf_score', 0),
        state.get('pm_score', 0),
        state.get('swe_score', 0)
    ]
    failing_critics = sum(1 for s in scores if s < 8)
    passing_critics = 4 - failing_critics
    
    if not quiet:
        print(f"[Synthesizer] Committee Vote: {passing_critics} passing, {failing_critics} failing", file=sys.stderr)
        if failing_critics >= 2:
            print(f"[Synthesizer] Majority consensus: Continue refinement", file=sys.stderr)
        else:
            print(f"[Synthesizer] Majority consensus: Quality threshold met! ✓", file=sys.stderr)
    
    return {
        "synthesized_feedback": response.content,
        "critique": response.content,  # For backward compatibility
        "score": min(scores) if scores else 0  # Use lowest score for overall state
    }


# ============================================================================
# LEGACY CRITIC NODE (kept for backward compatibility)
# ============================================================================

def critic_node(state: DocumentState) -> dict:
    """
    The Critic node evaluates the draft and provides scored feedback.
    
    Returns a score (1-10) and specific actionable feedback.
    """
    quiet = state.get('quiet', False)
    
    # Show status
    if not quiet:
        print("\n[Critic] Evaluating draft...", file=sys.stderr, flush=True)
    
    prompt = f"""Please evaluate the following document draft:

{state['current_draft']}

Provide your assessment following the required format."""
    
    # Invoke the LLM (not streaming for Critic - we just need the score)
    response = llm.invoke([
        SystemMessage(content=CRITIC_SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    # Parse the score from the response
    score = _extract_score(response.content)
    
    # Show score immediately
    if not quiet:
        if score >= 8:
            print(f"[Critic] Score: {score}/10 - Quality threshold met! ✓", file=sys.stderr)
        else:
            print(f"[Critic] Score: {score}/10 - Continuing refinement", file=sys.stderr)
    
    return {
        "critique": response.content,
        "score": score
    }


def _extract_score(critique_text: str) -> int:
    """Extract the numerical score from the critic's response."""
    # Look for "SCORE: X" pattern
    match = re.search(r'SCORE:\s*(\d+)', critique_text, re.IGNORECASE)
    if match:
        score = int(match.group(1))
        # Clamp between 1 and 10
        return max(1, min(10, score))
    
    # Default to 5 if we can't parse the score
    return 5

