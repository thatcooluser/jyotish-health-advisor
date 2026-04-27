#!/bin/bash
set -e

PYTHON=$(which python3.13 2>/dev/null || /opt/homebrew/bin/python3.13 2>/dev/null || echo "")

if [ -z "$PYTHON" ]; then
  echo "Python 3.13 not found. Trying python3..."
  PYTHON=$(which python3)
fi

echo "Using: $($PYTHON --version)"

# Create venv if it doesn't exist
if [ ! -d "venv" ]; then
  $PYTHON -m venv venv
  echo "Virtual environment created."
fi

source venv/bin/activate

pip install --upgrade pip --quiet
pip install -r requirements.txt

echo ""
echo "Setup complete! Now run:"
echo "  source venv/bin/activate"
echo "  python pdf_extractor.py"
echo "  python knowledge_base.py"
echo "  python app.py"
