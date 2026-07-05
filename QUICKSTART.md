# Quick Start Guide

## Option 1: Automated Setup (Recommended)

Double-click `start.bat` in the project root folder. This will:
1. Install all dependencies automatically
2. Start the Flask server
3. Open your browser to http://127.0.0.1:5000

## Option 2: Manual Setup

### Step 1: Install Dependencies

Open Command Prompt in the project folder and run:

```bash
cd backend
pip install -r requirements.txt
```

**Note:** This will download 2-5 GB of AI models (Whisper, Sentence Transformers, PyTorch). 
It may take 10-20 minutes depending on your internet speed.

### Step 2: Configure API Key

1. Open `.env` file in the project root
2. Replace `your_api_key_here` with your actual Gemini API key
3. Get a key from: https://aistudio.google.com/app/apikey

### Step 3: Run the Server

```bash
cd backend
python app.py
```

### Step 4: Open Browser

Visit: http://127.0.0.1:5000

## Troubleshooting

### "Module not found" errors
Run: `pip install -r requirements.txt` again

### Port 5000 already in use
Edit `.env` and change `FLASK_PORT=5000` to another port like `5001`

### API key errors
Make sure your Gemini API key is correctly set in `.env`

## Features

- Paste any YouTube URL to process
- AI transcription with Whisper
- Smart summarization with Gemini 2.5
- Ask questions about the video content
- Download PDF reports

## System Requirements

- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- 5GB free disk space
- Internet connection for API calls
