# Quick Start Guide

## Prerequisites

- **Python 3.8+** — [Download](https://www.python.org/downloads/)
- **FFmpeg** — Required for audio extraction. [Installation guide](https://ffmpeg.org/download.html)
  - Windows: `winget install FFmpeg` or download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- **Google Gemini API key** — Get one free at [Google AI Studio](https://aistudio.google.com/app/apikey)

## Setup

### 1. Clone and configure

```bash
git clone https://github.com/<your-username>/youtube-ai-knowledge-hub
cd youtube-ai-knowledge-hub
cp .env.example .env
```

Edit `.env` and set your `GEMINI_API_KEY`.

### 2. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

> **First run note:** This downloads Whisper, Sentence Transformers, and PyTorch (~2–5 GB total). It can take 10–20 minutes depending on your connection.

### 3. Start the server

```bash
python app.py
```

### 4. Open the app

Visit **http://127.0.0.1:5000** in your browser.

## Windows Auto-Start

Double-click `start.bat` in the project root. It installs dependencies and starts the server automatically.

## Linux / macOS

```bash
chmod +x run.sh
./run.sh
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| Port 5000 in use | Change `FLASK_PORT` in `.env` (e.g., `5001`) |
| API key errors | Verify `GEMINI_API_KEY` is set correctly in `.env` |
| FFmpeg not found | Install FFmpeg and ensure it's in your `PATH` |
| Download fails | The video may be private or region-restricted |
| Out of memory | Close other applications; Whisper requires ~2 GB RAM |

## Next Steps

- Process your first video on the landing page
- Browse processed videos on the Dashboard
- Ask questions and download PDF reports from the Q&A page
