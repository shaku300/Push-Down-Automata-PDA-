#!/bin/bash
# Quick start script for PyPDA

echo "=========================================="
echo "PyPDA - Quick Start"
echo "=========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "Error: app.py not found."
    echo "Please run this script from the pypda/ directory"
    exit 1
fi

# Check if Flask is installed
if ! python -c "import flask" 2>/dev/null; then
    echo "Flask not found. Installing..."
    pip install -r requirements.txt
    echo ""
fi

echo "Starting PyPDA server..."
echo ""
echo "Once started, open your browser to:"
echo "  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

python app.py
