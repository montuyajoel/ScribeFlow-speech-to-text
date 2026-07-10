# ScribeFlow — Local Speech-to-Text Transcription Website

ScribeFlow is a private, free, and accurate web application for local audio transcription. It runs OpenAI's Whisper models locally on your computer via `faster-whisper` with an optimized CTranslate2 engine, providing up to 4x faster execution and lower memory usage compared to standard PyTorch implementations.

The app features a premium glassmorphic dark interface that updates the transcription in real-time block-by-block and synchronizes text timestamps with audio playback.

---

## ✨ Features

- **Local & Private**: All audio files are processed entirely on your local machine; nothing is uploaded to external APIs.
- **Drag-and-Drop Uploader**: Supports `.m4a`, `.mp3`, `.wav`, `.ogg`, `.flac`, `.aac`, and `.webm` formats (supports large files up to 100MB+).
- **Model Selection dropdown**: Choose between model sizes based on your CPU/RAM and accuracy needs:
  - **Tiny**: Fastest execution, low RAM requirements, basic accuracy.
  - **Base** (Recommended): Balanced speed and quality.
  - **Small**: High accuracy, moderate speed.
  - **Medium**: Excellent accuracy, slower speed, high RAM requirements.
- **Interactive Segments**: Segment-by-segment timestamp views. Click on any sentence to jump the audio player to that exact timestamp. The spoken sentence highlights dynamically during playback.
- **Paragraph View**: Combines segments into a clean, continuous paragraph layout.
- **Interactive Search**: Instantly filter segments and highlight keywords in real-time.
- **Rich Exports**: Export your finished transcriptions to **Plain Text (`.txt`)**, **Subtitles (`.srt`)**, or **WebVTT (`.vtt`)**, or click **Copy** to copy the text to your clipboard.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.11+, Flask, `faster-whisper` (CTranslate2), `av`, `Flask-Cors`
- **Frontend**: Single Page Application using HTML5, Vanilla CSS3 (Custom Properties, Glassmorphism, CSS Variables), ES6+ JavaScript, Lucide SVG Icons

---

## 🚀 Getting Started

### 📋 Prerequisites

- **Python 3.11+**: Check with `python3 --version`.
- **Homebrew** (macOS): Check with `brew --version` (used to automatically install `ffmpeg` and `pkg-config`).

### 📦 Setup & Installation

1. Clone or navigate to the project directory:
   ```bash
   cd "/Users/j.a.montuya/Documents/Speech-to-Text Summarizer"
   ```

2. Make scripts executable:
   ```bash
   chmod +x setup.sh run.sh
   ```

3. Run the setup script to install `ffmpeg` (via Homebrew) and configure the Python virtual environment with dependencies:
   ```bash
   ./setup.sh
   ```

### ⚡ Starting the Website

To start the server and automatically launch the website in your browser:
```bash
./run.sh
```

The server will run on `http://127.0.0.1:5000`.

---

## 📂 Project Structure

```
Speech-to-Text Summarizer/
├── app.py                  # Flask backend server & API endpoints
├── requirements.txt        # Locked Python library requirements
├── setup.sh                # Setup script (Venv & Brew dependencies)
├── run.sh                  # Startup script (starts server & opens browser)
├── templates/
│   └── index.html          # Glassmorphic Single Page Application
└── uploads/                # Temporary directory for uploaded audio (auto-cleaned)
```
