"""LangGraph workflow definition for the Document Committee."""
from langgraph.graph import StateGraph, END
from .state import DocumentState
from .nodes import writer_node, critic_node


def should_continue(state: DocumentState) -> str:
    """
    Conditional edge function that decides whether to continue iterating.
    
    Continue if:
    - Score < 8 AND
    - Revision count < 3
    
    Otherwise, end the workflow.
    """
    score = state.get('score', 0)
    revision_count = state.get('revision_count', 0)
    
    # Maximum 3 iterations (initial + 2 refinements)
    MAX_ITERATIONS = 3
    QUALITY_THRESHOLD = 8
    
    if score < QUALITY_THRESHOLD and revision_count < MAX_ITERATIONS:
        return "writer"
    else:
        return END


def create_workflow() -> StateGraph:
    """
    Creates and compiles the Document Committee workflow graph.
    
    Flow:
    START -> writer -> critic -> [conditional]
                                      |
                                      v
                            score >= 8 OR iterations >= 3? -> END
                            score < 8 AND iterations < 3? -> writer
    """
    # Initialize the StateGraph
    workflow = StateGraph(DocumentState)
    
    # Add nodes
    workflow.add_node("writer", writer_node)
    workflow.add_node("critic", critic_node)
    
    # Set the entry point
    workflow.set_entry_point("writer")
    
    # Add edges
    workflow.add_edge("writer", "critic")
    
    # Add conditional edge from critic
    workflow.add_conditional_edges(
        "critic",
        should_continue,
        {
            "writer": "writer",
            END: END
        }
    )
    
    # Compile the graph
    return workflow.compile()

