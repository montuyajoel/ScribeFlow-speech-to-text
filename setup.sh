#!/bin/bash

# Exit on error
set -e

echo "=== ScribeFlow Setup ==="

# 1. Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 is not installed. Please install Python 3.11+."
    exit 1
fi
echo "✅ Python 3 found."

# 2. Check or install ffmpeg
echo "Checking ffmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    # Check standard macOS homebrew paths just in case PATH is not updated
    if [ -f "/opt/homebrew/bin/ffmpeg" ]; then
        echo "✅ ffmpeg found in /opt/homebrew/bin/ffmpeg"
        export PATH="/opt/homebrew/bin:$PATH"
    elif [ -f "/usr/local/bin/ffmpeg" ]; then
        echo "✅ ffmpeg found in /usr/local/bin/ffmpeg"
        export PATH="/usr/local/bin:$PATH"
    else
        echo "⚠️ ffmpeg is missing. Whisper requires ffmpeg to process audio files."
        if command -v brew &> /dev/null; then
            echo "Installing ffmpeg via Homebrew..."
            brew install ffmpeg
        else
            echo "❌ Homebrew is not installed. Please install Homebrew or install ffmpeg manually."
            exit 1
        fi
    fi
else
    echo "✅ ffmpeg is installed."
fi

# 3. Create virtual environment
echo "Creating virtual environment in .venv..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "✅ Virtual environment created."
else
    echo "✅ Virtual environment already exists."
fi

# 4. Install dependencies
echo "Installing dependencies..."
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
echo "✅ Python dependencies installed."

echo "=== Setup Complete! ==="
echo "You can now run './run.sh' to start the application."
