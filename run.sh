#!/usr/bin/env bash

# Exit on error
set -e

echo "=== Starting ScribeFlow ==="

###############################################
# Detect OS
###############################################

OS="$(uname -s)"

case "$OS" in
    Darwin*)
        PLATFORM="mac"
        VENV_PYTHON=".venv/bin/python"
        ;;
    Linux*)
        PLATFORM="linux"
        VENV_PYTHON=".venv/bin/python"
        ;;
    MINGW*|MSYS*|CYGWIN*)
        PLATFORM="windows"
        VENV_PYTHON=".venv/Scripts/python.exe"
        ;;
    *)
        echo "❌ Unsupported platform: $OS"
        exit 1
        ;;
esac

echo "Platform: $PLATFORM"

###############################################
# Verify virtual environment
###############################################

if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found."
    echo "Run setup.sh first."
    exit 1
fi

if [ ! -f "$VENV_PYTHON" ]; then
    echo "❌ Virtual environment is corrupted."
    echo "Run setup.sh again."
    exit 1
fi

###############################################
# Ensure ffmpeg is available
###############################################

if ! command -v ffmpeg >/dev/null 2>&1; then

    if [ "$PLATFORM" = "mac" ]; then

        if [ -f "/opt/homebrew/bin/ffmpeg" ]; then
            export PATH="/opt/homebrew/bin:$PATH"

        elif [ -f "/usr/local/bin/ffmpeg" ]; then
            export PATH="/usr/local/bin:$PATH"

        else
            echo "❌ ffmpeg not found."
            exit 1
        fi

    elif [ "$PLATFORM" = "windows" ]; then

        echo "❌ ffmpeg is not on PATH."
        echo "Install with:"
        echo "winget install Gyan.FFmpeg"
        exit 1

    else

        echo "❌ ffmpeg not found."
        exit 1

    fi
fi

echo "✅ ffmpeg found."

###############################################
# Open browser
###############################################

URL="http://127.0.0.1:5000"

echo "Opening $URL..."

case "$PLATFORM" in
    mac)
        (sleep 2 && open "$URL") &
        ;;
    linux)
        (sleep 2 && xdg-open "$URL") &
        ;;
    windows)
        (
            sleep 2
            cmd.exe /c start "" "$URL"
        ) &
        ;;
esac

###############################################
# Start Flask
###############################################

echo "Starting Flask backend..."

"$VENV_PYTHON" app.py