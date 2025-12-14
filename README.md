# AutoDocCommittee

AI-powered document refinement using the **Boardroom Pattern** - a multi-agent system where a Writer and 4 specialist Critics collaborate to polish your documents.

## Overview

AutoDocCommittee uses a LangGraph-based workflow with a **Committee of Expert Critics**:
- **The Writer** refines and polishes your content for clarity and impact
- **4 Specialist Critics** evaluate from different perspectives:
  - **Venture Capitalist**: Business viability, market opportunity, ROI
  - **Logical Fallacy Expert**: Argument quality, reasoning, evidence
  - **Product Manager**: User focus, clarity, actionability
  - **Principal SWE**: Technical feasibility, accuracy, scalability
- **The Synthesizer** aggregates feedback and determines consensus
- They iterate up to 3 times until majority consensus (3+ critics score >= 8/10)

## Architecture

```
Document → Writer → VC Critic → LF Critic → PM Critic → SWE Critic → Synthesizer
                ↑                                                          |
                └──────────────── [Majority Pass?] ─────────────────────┘
                                  [Majority Fail] → Prioritized Feedback
```

**Consensus Logic**: Continue refinement if 2+ critics score < 8 (majority fail)

## Setup

### Quick Setup (Recommended)

Use the automated setup script:

```bash
chmod +x setup.sh
./setup.sh
```

This will create a virtual environment, install dependencies, and set up your `.env` file.

### Manual Setup

1. **Create and activate virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate     # On Windows
```

2. **Install dependencies:**
```bash
pip install -r src/requirements.txt
```

3. **Configure API key:**
```bash
# Copy the example env file
cp src/env/.example.env src/env/.env

# Edit src/env/.env and add your OpenAI API key
nano src/env/.env
```

Add your key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Get your API key from: https://platform.openai.com/api-keys

## Usage

**Important:** Make sure your virtual environment is activated first:
```bash
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate     # On Windows
```

### Basic Usage (Auto-saves to output/ directory)
```bash
python -m src.main path/to/document.md
# Output: output/document_polished_20251213_120000.md
# Shows real-time streaming of the Writer's output
```

### Custom Output Path
```bash
python -m src.main path/to/document.md --output polished.md
```

### Print to Stdout
```bash
python -m src.main path/to/document.md --stdout
```

### Verbose Mode (See iteration details)
```bash
python -m src.main path/to/document.md --verbose
```

### Quiet Mode (No streaming, for scripts)
```bash
python -m src.main path/to/document.md --quiet
# Suppresses real-time streaming output
```

### Try the Example Document
```bash
python -m src.main example_document.md --verbose
```

### Output Without Metadata Header
```bash
python -m src.main document.md --no-metadata
```

## Supported Formats

- Plain text (`.txt`)
- Markdown (`.md`)

## Output Format

By default, output files include a YAML frontmatter header with metadata:

```markdown
---
source: example_document.md
refined_by: AutoDocCommittee
model: gpt-5.2-thinking
iterations: 2
final_score: 9/10
timestamp: 2025-12-13 12:00:00
---

# Your Polished Document Content...
```

Use `--no-metadata` to omit this header.

## Real-Time Progress

By default, the system shows **real-time streaming output** as documents are refined:

- **Writer**: See text being generated word-by-word as the AI writes
- **Critic**: Status updates showing evaluation progress and scores
- **Progress indicators**: Clear feedback at each iteration

```
[Writer] Drafting...
# Product Strategy Document
## Executive Summary
Our company stands at a pivotal...

[Critic] Evaluating draft...
[Critic] Score: 7/10 - Continuing refinement

[Writer] Refining based on feedback...
# Product Strategy Document
## Executive Summary
Our organization faces a critical...

[Critic] Evaluating draft...
[Critic] Score: 9/10 - Quality threshold met! ✓
```

Use `--quiet` to suppress streaming for scripted usage.

## The Committee Members

### 🎯 Specialist Critics

| Role | Focus | Evaluation Criteria |
|------|-------|---------------------|
| **Venture Capitalist** | Business viability | Market size, competitive moat, scalability, ROI potential, business model clarity |
| **Logical Fallacy Expert** | Argument quality | Logical consistency, evidence quality, reasoning gaps, unsupported claims, cause-and-effect |
| **Product Manager** | User/product focus | Clarity, user value, actionability, prioritization, measurability |
| **Principal SWE** | Technical accuracy | Feasibility, implementation details, scalability, technical debt, architecture soundness |

### 🤝 The Synthesizer

The Synthesizer Agent:
1. Collects feedback from all 4 critics
2. **Counts votes**: How many critics scored < 8?
3. **Extracts priority issues**: Picks 3-5 most critical points
4. **Makes decision**:
   - **2+ critics fail** → Continue refinement with prioritized feedback
   - **3+ critics pass** → Quality threshold met, finalize document

## How It Works

1. **Initial Draft**: The Writer creates a polished first draft from your original document
2. **Committee Review**: 4 specialist critics evaluate in sequence:
   - VC Critic assesses business viability
   - Logical Fallacy Expert checks reasoning quality
   - PM Critic evaluates user focus and clarity
   - Principal SWE checks technical accuracy
3. **Synthesis**: The Synthesizer aggregates feedback and counts votes
4. **Decision**: 
   - If 2+ critics score < 8 (majority fail) → Writer refines based on prioritized feedback
   - If 3+ critics score >= 8 (majority pass) → Document is finalized
5. **Iteration**: Repeat steps 2-4 until consensus or max 3 iterations

## Example

```bash
python -m src.main strategy_draft.md --output strategy_final.md --verbose
```

Output:
```
Loading document: strategy_draft.md
Document loaded: 5432 characters

Initializing Document Committee workflow...
Starting refinement process...

============================================================
Iteration 1 Complete
Score: 6/10
============================================================

Critic Feedback:
SCORE: 6

FEEDBACK:
- Opening paragraph lacks a clear hook
- Section 2 contains weak, passive language
- Logic gap in the competitive analysis section
...

============================================================
Iteration 2 Complete
Score: 9/10
============================================================

============================================================
Refinement Complete!
Total Iterations: 2
Final Score: 9/10
============================================================

Polished document saved to: strategy_final.md
```

## Project Structure

```
AutoDocCommittee/
├── src/
│   ├── main.py          # CLI entrypoint
│   ├── graph.py         # LangGraph workflow definition
│   ├── nodes.py         # Writer and Critic node logic
│   ├── state.py         # TypedDict state definition
│   ├── prompts.py       # System prompts for each agent
│   ├── requirements.txt # Dependencies
│   └── env/
│       ├── .env         # Your API key (not committed)
│       └── .example.env # Template
├── output/              # Default output directory (auto-created)
├── venv/                # Virtual environment
└── example_document.md  # Sample document for testing
```

## Configuration

### Model Selection
Edit `src/nodes.py` to change the OpenAI model:
```python
llm = ChatOpenAI(
    model="gpt-5.2",  # Current: Best balance for document refinement
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY")
)
```

**Available GPT-5.x Models**:
- `gpt-5.2` - Latest flagship model (**recommended**)
- `gpt-5.2-pro` - Highest quality, slower
- `gpt-5.1` - Previous generation
- `gpt-5` - Base GPT-5 model

**Legacy Models** (Still available):
- `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4-turbo`

### Quality Threshold
Edit `src/graph.py` to change the score threshold:
```python
QUALITY_THRESHOLD = 8  # Change to 7 for looser standards, 9 for stricter
```

### Max Iterations
Edit `src/graph.py` to change max refinement loops:
```python
MAX_ITERATIONS = 3  # Increase for more refinement attempts
```

## License

MIT

