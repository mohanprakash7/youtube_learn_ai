# YouTube AI Knowledge Hub

Transcribe, summarize, and chat with any YouTube video using AI. Dropping a URL gives you a full transcript, an AI-generated summary, and a Q&A interface that answers questions based only on the video content.

## Features

- **YouTube URL or file upload** — paste a link or upload audio/video (mp3, mp4, wav, m4a, webm)
- **AI transcription** — powered by Whisper for accurate speech-to-text
- **Smart summarization** — Gemini 2.5 generates concise executive summaries
- **Q&A on video content** — ask questions and get answers grounded in the transcript using RAG
- **PDF reports** — downloadable reports with summary, transcript, and chat history
- **Streaming progress** — real-time feedback during processing
- **Embedding cache** — first question processes the transcript; follow-ups are instant

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, Flask |
| Frontend | Vanilla JS, CSS |
| Transcription | OpenAI Whisper |
| LLM / Embeddings | Google Gemini 2.5 |
| Similarity Search | Sentence Transformers + cosine similarity |
| PDF Generation | WeasyPrint / HTML-to-PDF |
| Audio Processing | FFmpeg / yt-dlp |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/<your-username>/youtube-ai-knowledge-hub
cd youtube-ai-knowledge-hub

# Set up backend
cd backend
pip install -r requirements.txt

# Configure your API key
cp ../.env.example ../.env
# Edit .env and set GEMINI_API_KEY (get one at https://aistudio.google.com/app/apikey)

# Run
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

> See [QUICKSTART.md](QUICKSTART.md) for detailed setup including FFmpeg requirements and troubleshooting.

## Usage

1. Paste a YouTube URL or upload a media file
2. Wait for download → transcription → summarization (typically 1–3 min)
3. Ask questions about the video content
4. Download a PDF report with everything included

## Project Structure

```
youtube_app/
├── backend/
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Environment-based configuration
│   ├── requirements.txt
│   ├── routes/
│   │   ├── video_routes.py     # /process, /list_videos, /get_video
│   │   ├── qa_routes.py        # /ask
│   │   └── download_routes.py  # PDF download
│   ├── services/
│   │   ├── youtube_downloader.py
│   │   ├── transcriber.py
│   │   ├── summarizer.py
│   │   └── pdf_generator.py
│   ├── models/
│   │   ├── video_model.py
│   │   └── qa_model.py
│   └── utils/
│       └── file_utils.py
├── frontend/
│   ├── index.html              # Landing page (URL/file input)
│   ├── dashboard.html          # Processed video grid
│   ├── qa.html                 # Three-panel Q&A interface
│   ├── css/style.css
│   └── js/
│       ├── config.js
│       ├── upload.js
│       ├── dashboard.js
│       └── qa.js
├── .env.example
├── .gitignore
├── start.bat                   # Windows one-click launcher
└── run.sh                      # Linux/macOS launcher
```

## Configuration

All settings are managed through environment variables in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | — | Google Gemini API key (required) |
| `FLASK_HOST` | `127.0.0.1` | Server bind address |
| `FLASK_PORT` | `5000` | Server port |
| `FLASK_DEBUG` | `True` | Enable debug mode |
| `MAX_FILE_SIZE_MB` | `100` | Maximum upload file size |
| `MAX_PROCESSED_VIDEOS` | `50` | Videos kept before cleanup |

## Privacy

- All video processing runs locally on your machine
- Only relevant transcript snippets are sent to the AI (not full content)
- No data is collected or sent to third parties beyond the Gemini API
- Old files are cleaned up automatically

## Requirements

- Python 3.8+
- FFmpeg (for audio extraction)
- 4 GB RAM minimum (8 GB recommended)
- 5 GB free disk space (for Whisper and embedding models on first run)
- Google Gemini API key

## License

MIT

---

*Built with Flask, Whisper AI, Google Gemini 2.5, Sentence Transformers, and yt-dlp.*
