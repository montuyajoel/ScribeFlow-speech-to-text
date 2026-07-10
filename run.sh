#!/bin/bash

# Exit on error
set -e

echo "=== Starting ScribeFlow ==="

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Error: Virtual environment .venv not found. Please run './setup.sh' first."
    exit 1
fi

# Ensure ffmpeg is in PATH if installed via Homebrew but not in current shell PATH
if ! command -v ffmpeg &> /dev/null; then
    if [ -f "/opt/homebrew/bin/ffmpeg" ]; then
        export PATH="/opt/homebrew/bin:$PATH"
    elif [ -f "/usr/local/bin/ffmpeg" ]; then
        export PATH="/usr/local/bin:$PATH"
    fi
fi

# Open default browser after a short delay to let Flask start
echo "Opening http://127.0.0.1:5000 in your browser..."
(sleep 2 && open http://127.0.0.1:5000) &

# Run the Flask backend
echo "Starting Flask backend server..."
.venv/bin/python3 app.py
