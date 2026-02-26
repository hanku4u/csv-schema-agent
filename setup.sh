#!/bin/bash
set -e

echo "🦞 CSV Schema Agent Setup (using uv)"
echo "====================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed"
    echo "Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

echo "✓ uv is installed"

# Install dependencies
echo "Installing dependencies with uv..."
uv sync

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
echo "To use the FastAPI app:"
echo "  1. Edit .env with your API credentials"
echo "  2. Run: uv run uvicorn api:app --reload"
echo "  3. Visit: http://localhost:8000/docs"
echo ""
echo "Or use the client library:"
echo "  uv run python client.py"
echo ""
