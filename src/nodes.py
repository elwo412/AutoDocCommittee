"""Node functions for the Writer and Critic agents."""
import os
import re
import sys
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from .state import DocumentState
from .prompts import WRITER_SYSTEM_PROMPT, CRITIC_SYSTEM_PROMPT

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
    On subsequent iterations: Refines based on critique feedback.
    """
    quiet = state.get('quiet', False)
    
    if state.get('critique'):
        # Refine based on critique
        prompt = f"""Here is the current draft:

{state['current_draft']}

The Critic has provided the following feedback:

{state['critique']}

Please revise the draft to address all the feedback points. Maintain the core message while improving quality."""
        status_msg = "[Writer] Refining based on feedback..."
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

