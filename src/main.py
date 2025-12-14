"""CLI entrypoint for the Document Committee."""
import argparse
import sys
from datetime import datetime
from pathlib import Path
from .graph import create_workflow
from .state import DocumentState
from .nodes import MODEL_NAME

# Default output directory for polished documents
DEFAULT_OUTPUT_DIR = "output"


def load_document(file_path: str) -> str:
    """Load document content from a file."""
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if not content.strip():
        raise ValueError(f"Document is empty: {file_path}")
    
    return content


def save_document(content: str, file_path: str) -> None:
    """Save document content to a file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def get_default_output_path(input_path: str) -> str:
    """Generate default output path based on input filename with timestamp."""
    input_name = Path(input_path).stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return str(Path(DEFAULT_OUTPUT_DIR) / f"{input_name}_polished_{timestamp}.md")


def format_output_document(
    draft: str,
    input_path: str,
    iterations: int,
    score: int,
    model: str = MODEL_NAME
) -> str:
    """Format the final document with YAML frontmatter metadata header."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = f"""---
source: {input_path}
refined_by: AutoDocCommittee
model: {model}
iterations: {iterations}
final_score: {score}/10
timestamp: {timestamp}
---

"""
    return header + draft


def print_iteration_summary(state: DocumentState) -> None:
    """Print a summary of the current iteration."""
    revision = state.get('revision_count', 0)
    score = state.get('score', 'N/A')
    
    print(f"\n{'='*60}")
    print(f"Iteration {revision} Complete")
    print(f"Score: {score}/10")
    print(f"{'='*60}\n")
    
    if state.get('critique'):
        print("Critic Feedback:")
        print(state['critique'])
        print(f"\n{'='*60}\n")


def main():
    """Main CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="AutoDocCommittee - AI-powered document refinement using the Boardroom Pattern",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Refine a document (saves to output/<name>_polished_<timestamp>.md)
  python -m src.main document.md

  # Refine a document with custom output path
  python -m src.main document.md --output polished.md

  # Print to stdout instead of saving to file
  python -m src.main document.md --stdout

  # Show verbose iteration details
  python -m src.main document.md --verbose

  # Output without metadata header
  python -m src.main document.md --no-metadata

  # Quiet mode for scripted usage (no streaming)
  python -m src.main document.md --quiet
        """
    )
    
    parser.add_argument(
        'input',
        type=str,
        help='Path to the input document (txt or md)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help=f'Path to save the polished document (default: {DEFAULT_OUTPUT_DIR}/<name>_polished_<timestamp>.md)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show detailed iteration feedback'
    )
    
    parser.add_argument(
        '--stdout',
        action='store_true',
        help='Print to stdout instead of saving to file'
    )
    
    parser.add_argument(
        '--no-metadata',
        action='store_true',
        help='Omit YAML frontmatter metadata from output'
    )
    
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress streaming output (for scripted usage)'
    )
    
    args = parser.parse_args()
    
    try:
        # Load the document
        print(f"Loading document: {args.input}")
        original_content = load_document(args.input)
        print(f"Document loaded: {len(original_content)} characters\n")
        
        # Initialize the workflow
        print("Initializing Document Committee workflow...")
        app = create_workflow()
        
        # Prepare initial state
        initial_state: DocumentState = {
            "original_content": original_content,
            "current_draft": original_content,
            "critique": None,
            "score": None,
            "revision_count": 0,
            "quiet": args.quiet,
            # Specialist critic fields
            "vc_critique": None,
            "vc_score": None,
            "lf_critique": None,
            "lf_score": None,
            "pm_critique": None,
            "pm_score": None,
            "swe_critique": None,
            "swe_score": None,
            "synthesized_feedback": None
        }
        
        # Run the workflow
        print("Starting refinement process...\n")
        final_state = initial_state.copy()
        
        for state_update in app.stream(initial_state):
            # state_update is a dict with node names as keys, values are partial state updates
            if args.verbose:
                for node_name, node_state in state_update.items():
                    if node_name == "critic":
                        print_iteration_summary(node_state)
            
            # Merge all node updates into final_state
            for node_name, node_state in state_update.items():
                final_state.update(node_state)
        
        # Get the final draft
        final_draft = final_state.get('current_draft', final_state.get('original_content', ''))
        final_score = final_state.get('score', 'N/A')
        iterations = final_state.get('revision_count', 0)
        
        print(f"\n{'='*60}")
        print(f"Refinement Complete!")
        print(f"Total Iterations: {iterations}")
        print(f"Final Score: {final_score}/10")
        print(f"{'='*60}\n")
        
        # Format output with metadata header (unless disabled)
        if not args.no_metadata:
            output_content = format_output_document(
                draft=final_draft,
                input_path=args.input,
                iterations=iterations,
                score=final_score if isinstance(final_score, int) else 0
            )
        else:
            output_content = final_draft
        
        # Output the result
        if args.stdout:
            print("Polished Document:")
            print(f"\n{'='*60}\n")
            print(output_content)
            print(f"\n{'='*60}\n")
        else:
            output_path = args.output or get_default_output_path(args.input)
            save_document(output_content, output_path)
            print(f"Polished document saved to: {output_path}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
