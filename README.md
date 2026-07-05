# 🎥 YouTube AI Knowledge Hub

*Turn any YouTube video into your personal AI-powered study buddy!*

Ever watched a long YouTube video and wished you could just ask it questions? Or needed to quickly find that one important point buried in a 2-hour lecture? This app does exactly that – it downloads YouTube videos, transcribes them using AI, and lets you chat with the content like you're talking to the video creator themselves.

## ✨ What This App Does

🎯 **Drop in a YouTube URL** → Get an instant AI transcript  
🧠 **Ask any question** → Get answers based only on the video content  
📄 **Download a beautiful PDF** → Complete with summary, transcript, and your Q&A session  
⚡ **Lightning fast** → Cached embeddings make follow-up questions instant  

## 🚨 Quick Security Note

**Hey! Before you start:**

The API key in your `.env` file might be visible in this repo. Here's how to fix that in 30 seconds:

1. **Get a fresh API key** from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. **Replace the key** in your `.env` file
3. **Double-check** your `.env` is in `.gitignore` (it should be!)

```bash
# If .env was accidentally committed, remove it:
git rm --cached .env
git add .gitignore
```

## 🏃‍♂️ Quick Start

**Option 1: Super Easy (Windows)**
```bash
# Just double-click this file:
start.bat
```

**Option 2: Manual Setup**
```bash
# Install the magic
cd backend
pip install -r requirements.txt

# Add your API key to .env (copy from .env.example)
# Then start the show:
python app.py
```

**Open your browser:** http://127.0.0.1:5000

## 🎮 How to Use

1. **Paste any YouTube URL** (lectures, podcasts, tutorials, whatever!)
2. **Watch the magic happen** – download → transcribe → summarize (takes 1-3 minutes)
3. **Start asking questions** like:
   - "What were the main points about machine learning?"
   - "Did they mention any book recommendations?"
   - "Summarize the section about climate change"
4. **Download your PDF report** with everything included

## 🔐 Privacy & Security

**Your data stays yours:**
- ✅ Videos processed locally on your machine
- ✅ Only relevant text snippets sent to AI (not full transcripts)
- ✅ File size limits (100MB max)
- ✅ Automatic cleanup of old files
- ✅ No tracking, no data collection

## ⚙️ Customize Your Experience

Edit your `.env` file to tweak things:

```env
MAX_FILE_SIZE_MB=100          # How big can uploaded files be?
MAX_PROCESSED_VIDEOS=50       # How many videos to keep before cleanup?
ALLOWED_ORIGINS=http://localhost:3000  # CORS settings
```

## 🚀 Cool Features Under the Hood

- **Smart AI Chunking** – Breaks videos into digestible pieces for better answers
- **Embedding Cache** – First question takes time, rest are instant
- **RAG Technology** – Only sends relevant parts to AI, not everything
- **Beautiful PDFs** – Professional reports with thumbnails and chat history
- **Real-time Progress** – Watch your video get processed step by step
- **Multiple Formats** – Upload your own audio files too (mp3, mp4, wav, m4a, webm)

## 🤔 Troubleshooting

**App won't start?**
- Make sure you have Python 3.8+ installed
- Check if FFmpeg is installed (needed for audio processing)
- Verify your API key is valid

**Download stuck?**
- Some videos might be region-blocked or private
- Try a different video to test
- Check your internet connection

**Questions not working?**
- Wait 15-20 seconds if you hit rate limits
- Make sure the video actually contains speech
- Try rephrasing your question

## 💡 Pro Tips

- **Best results:** Use videos with clear speech (lectures, interviews, tutorials)
- **Ask specific questions:** "What did they say about X?" works better than "Tell me everything"
- **Follow-up questions:** After the first question, responses are lightning fast thanks to caching
- **PDF reports:** Perfect for sharing insights with colleagues or keeping notes

---

*Built with ❤️ using Flask, Whisper AI, Gemini 2.5, and a lot of coffee*
