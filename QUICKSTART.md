# Quick Start Guide

## 1. Setup (First Time Only)

```bash
# Run the setup script
chmod +x setup.sh
./setup.sh
```

## 2. Configure Your API Key

Edit `src/env/.env` and add your OpenAI API key:

```bash
# Open in your editor
nano src/env/.env

# Or use vi/vim
vi src/env/.env
```

Change:
```
OPENAI_API_KEY=your_api_key_here
```

To:
```
OPENAI_API_KEY=sk-proj-abc123...your-actual-key
```

Get your API key from: https://platform.openai.com/api-keys

## 3. Try the Example

```bash
# Activate the virtual environment (if not already active)
source venv/bin/activate

# Run the example document with verbose output
python -m src.main example_document.md --verbose
```

## 4. Use With Your Own Documents

```bash
# Process your document
python -m src.main your_document.md --output polished.md --verbose
```

## That's It!

The system will:
1. Polish your document (Writer)
2. Critique it (Critic gives score + feedback)
3. Refine based on feedback (Writer addresses issues)
4. Repeat until score ≥ 8/10 or 3 iterations complete

## Troubleshooting

### "Module not found" error
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r src/requirements.txt
```

### "Invalid API key" error
- Double-check your API key in `src/env/.env`
- Ensure there are no extra spaces or quotes
- Verify the key is active at https://platform.openai.com/api-keys

### Import errors
```bash
# Run from the project root directory
cd /path/to/AutoDocCommittee
python -m src.main your_document.md
```

