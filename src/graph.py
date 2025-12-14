"""LangGraph workflow definition for the Document Committee."""
from langgraph.graph import StateGraph, END
from .state import DocumentState
from .nodes import (
    writer_node,
    vc_critic_node,
    lf_critic_node,
    pm_critic_node,
    swe_critic_node,
    synthesizer_node
)


def should_continue(state: DocumentState) -> str:
    """
    Conditional edge function based on majority vote of 4 specialist critics.
    
    Continue if:
    - 2 or more critics scored < 8 (majority fail) AND
    - Revision count < 3
    
    Otherwise, end the workflow.
    """
    revision_count = state.get('revision_count', 0)
    
    # Gather all critic scores
    scores = [
        state.get('vc_score', 0),
        state.get('lf_score', 0),
        state.get('pm_score', 0),
        state.get('swe_score', 0)
    ]
    
    # Count failing critics (score < 8)
    failing_critics = sum(1 for s in scores if s < 8)
    
    # Maximum 3 iterations (initial + 2 refinements)
    MAX_ITERATIONS = 3
    
    # Majority vote: 2+ must fail to continue refining
    if failing_critics >= 2 and revision_count < MAX_ITERATIONS:
        return "writer"
    else:
        return END


def create_workflow() -> StateGraph:
    """
    Creates and compiles the Document Committee workflow graph.
    
    Flow:
    START -> writer -> vc_critic -> lf_critic -> pm_critic -> swe_critic -> synthesizer -> [conditional]
                                                                                              |
                                                                                              v
                                                                    majority pass OR max iterations? -> END
                                                                    majority fail? -> writer
    """
    # Initialize the StateGraph
    workflow = StateGraph(DocumentState)
    
    # Add nodes
    workflow.add_node("writer", writer_node)
    workflow.add_node("vc_critic", vc_critic_node)
    workflow.add_node("lf_critic", lf_critic_node)
    workflow.add_node("pm_critic", pm_critic_node)
    workflow.add_node("swe_critic", swe_critic_node)
    workflow.add_node("synthesizer", synthesizer_node)
    
    # Set the entry point
    workflow.set_entry_point("writer")
    
    # Add sequential edges through all critics
    workflow.add_edge("writer", "vc_critic")
    workflow.add_edge("vc_critic", "lf_critic")
    workflow.add_edge("lf_critic", "pm_critic")
    workflow.add_edge("pm_critic", "swe_critic")
    workflow.add_edge("swe_critic", "synthesizer")
    
    # Add conditional edge from synthesizer
    workflow.add_conditional_edges(
        "synthesizer",
        should_continue,
        {
            "writer": "writer",
            END: END
        }
    )
    
    # Compile the graph
    return workflow.compile()


