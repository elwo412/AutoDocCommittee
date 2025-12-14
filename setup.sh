#!/bin/bash

# Setup script for AutoDocCommittee

echo "==================================="
echo "AutoDocCommittee Setup"
echo "==================================="
echo ""

# Check if .env file exists
if [ -f "src/env/.env" ]; then
    echo "✓ .env file already exists"
else
    echo "Creating .env file from template..."
    if [ -f "src/env/.env.example" ]; then
        cp src/env/.env.example src/env/.env
        echo "✓ .env file created at src/env/.env"
    else
        mkdir -p src/env
        echo "# OpenAI API Configuration" > src/env/.env
        echo "OPENAI_API_KEY=your_api_key_here" >> src/env/.env
        echo "✓ .env file created at src/env/.env"
    fi
    echo ""
    echo "⚠️  IMPORTANT: Edit src/env/.env and add your OpenAI API key!"
    echo ""
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "✓ Virtual environment already exists"
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

echo ""
echo "Activating virtual environment and installing dependencies..."
source venv/bin/activate
pip install -q --upgrade pip
pip install -q -r src/requirements.txt

echo ""
echo "==================================="
echo "Setup Complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Edit src/env/.env and add your OpenAI API key"
echo "2. Activate the virtual environment: source venv/bin/activate"
echo "3. Run the example: python -m src.main example_document.md --verbose"
echo ""

