# Architecture Overview

## System Flow

```
User Input (URL / File)
        │
        ▼
  ┌─────────────┐
  │  /process   │  Streaming SSE endpoint
  └──────┬──────┘
         │
    ┌────┴────┐
    │ Download│  yt-dlp (YouTube) or direct upload
    └────┬────┘
         │
    ┌────┴────┐
    │Transcribe│  Whisper (local model)
    └────┬────┘
         │
    ┌────┴────┐
    │Summarize │  Gemini 2.5
    └────┬────┘
         │
    ┌────┴────┐
    │  PDF    │  HTML → PDF via WeasyPrint
    └────┬────┘
         │
    ┌────┴────────┐
    │ COMPLETED   │  Redirect to Q&A page
    └─────────────┘
```

## API Endpoints

### `POST /process`
Streams progress updates via Server-Sent Events (SSE). Accepts either:
- `Content-Type: application/json` with `{ "url": "..." }` (YouTube URL)
- `multipart/form-data` with a `file` field (audio/video upload)

Returns a `COMPLETED:` event with `{ transcript, summary, pdf_url, video_folder }`.

### `GET /list_videos`
Returns all processed videos with metadata (title, summary preview, creation date, status, source type).

### `GET /get_video/<folder_name>`
Returns full transcript, summary, PDF URL, video folder path, and metadata for a specific video.

### `POST /ask`
Accepts `{ question, transcript, video_folder }`. Uses RAG to retrieve relevant transcript chunks via Sentence Transformers embeddings and answers with Gemini 2.5.

### `GET /download_pdf/<folder_name>`
Downloads the generated PDF report.

### `GET /download_pdf_with_chat/<folder_name>`
Downloads a PDF that includes the Q&A chat history.

## Frontend Architecture

Three pages, all served statically by Flask:

| Page | Route | Purpose |
|------|-------|---------|
| Landing | `/` → `index.html` | URL input, file upload, process button, progress tracker |
| Dashboard | `/dashboard.html` | Grid of processed videos with thumbnails |
| Q&A | `/qa.html` | Three-panel: summary/transcript, YouTube player, AI chat |

State is passed between pages via `localStorage` (transcript, summary, pdf_url, video_folder).

## Data Flow: Q&A (RAG)

```
User Question
       │
       ▼
  ┌─────────────────┐
  │  Embed question  │  Sentence Transformers
  └────────┬────────┘
           │
           ▼
  ┌─────────────────────┐
  │  Cosine similarity   │  Compare against cached transcript chunks
  │  on chunk embeddings │
  └────────┬────────────┘
           │
           ▼
  ┌─────────────────────┐
  │  Top-k chunks sent   │
  │  to Gemini with      │
  │  question + prompt   │
  └────────┬────────────┘
           │
           ▼
       AI Response
```

Embeddings are cached per video folder so the first question triggers processing but follow-ups are instant.

## Storage Layout

```
backend/processed_videos/
└── yt_<video_id>/
    ├── audio.mp3          # Downloaded/extracted audio
    ├── transcript.txt     # Whisper output
    ├── summary.txt        # Gemini summary
    ├── report.pdf         # Generated PDF
    ├── embeddings.npy     # Cached chunk embeddings
    └── chunks.json        # Transcript chunks with metadata
```

## Key Design Decisions

- **SSE for progress** — Instead of polling, the `/process` endpoint streams real-time updates so the UI can show step-by-step progress without WebSocket complexity
- **localStorage for state** — Simple key-value pass-through between pages avoids a state management library
- **RAG over full transcript** — Sending only relevant chunks to the LLM reduces token usage and improves answer relevance
- **Embedding cache** — Sentence Transformers embeddings are persisted per video so repeated questions are fast
