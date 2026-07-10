#!/usr/bin/env bash

set -e

echo "=== ScribeFlow Setup ==="

###############################################
# Detect OS
###############################################

OS="$(uname -s)"

case "$OS" in
    Darwin*)
        PLATFORM="mac"
        PYTHON_CMD="python3"
        VENV_PIP=".venv/bin/pip"
        VENV_PYTHON=".venv/bin/python"
        ;;
    Linux*)
        PLATFORM="linux"
        PYTHON_CMD="python3"
        VENV_PIP=".venv/bin/pip"
        VENV_PYTHON=".venv/bin/python"
        ;;
    MINGW*|MSYS*|CYGWIN*)
        PLATFORM="windows"
        if command -v py >/dev/null 2>&1; then
            PYTHON_CMD="py"
        else
            PYTHON_CMD="python"
        fi
        VENV_PIP=".venv/Scripts/pip.exe"
        VENV_PYTHON=".venv/Scripts/python.exe"
        ;;
    *)
        echo "Unsupported platform: $OS"
        exit 1
        ;;
esac

echo "Platform: $PLATFORM"

###############################################
# Check Python
###############################################

if ! command -v "$PYTHON_CMD" >/dev/null 2>&1; then
    echo "❌ Python is not installed."
    exit 1
fi

echo "Using Python: $PYTHON_CMD"

###############################################
# Check FFmpeg
###############################################

if ! command -v ffmpeg >/dev/null 2>&1; then

    if [ "$PLATFORM" = "mac" ]; then

        if [ -f "/opt/homebrew/bin/ffmpeg" ]; then
            export PATH="/opt/homebrew/bin:$PATH"

        elif [ -f "/usr/local/bin/ffmpeg" ]; then
            export PATH="/usr/local/bin:$PATH"

        elif command -v brew >/dev/null 2>&1; then
            echo "Installing ffmpeg..."
            brew install ffmpeg

        else
            echo "❌ ffmpeg not found."
            exit 1
        fi

    elif [ "$PLATFORM" = "windows" ]; then

        echo "❌ ffmpeg not found."
        echo "Install it with one of the following:"
        echo "winget install Gyan.FFmpeg"
        echo "or"
        echo "choco install ffmpeg"

        exit 1

    else

        echo "❌ ffmpeg not found."
        echo "Install it using your package manager."
        exit 1

    fi
fi

echo "✅ ffmpeg found."

###############################################
# Create venv
###############################################

if [ ! -d ".venv" ]; then
    "$PYTHON_CMD" -m venv .venv
    echo "✅ Virtual environment created."
else
    echo "✅ Virtual environment already exists."
fi

###############################################
# Install dependencies
###############################################

"$VENV_PIP" install --upgrade pip
"$VENV_PIP" install -r requirements.txt

echo
echo "======================================"
echo "Setup Complete"
echo "======================================"

if [ "$PLATFORM" = "windows" ]; then
    echo "Activate:"
    echo ".venv\\Scripts\\activate"
else
    echo "Activate:"
    echo "source .venv/bin/activate"
fi