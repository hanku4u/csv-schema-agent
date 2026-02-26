#!/bin/bash
set -e

echo "🦞 CSV Schema Agent Setup"
echo "========================="
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check for .env
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  No .env file found!"
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "Please edit .env with your API credentials:"
    echo "  nano .env"
    echo ""
else
    echo "✓ .env file exists"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To use the agent:"
echo "  1. Edit .env with your API credentials"
echo "  2. Activate the venv: source venv/bin/activate"
echo "  3. Run: python main.py sample_data.csv"
echo ""
