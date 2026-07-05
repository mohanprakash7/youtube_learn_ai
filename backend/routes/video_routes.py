from flask import Blueprint, request, jsonify, Response
import os
import time
import json
import logging
from services.youtube_downloader import download_audio
from services.transcriber import transcribe_audio_file
from services.summarizer import summarize_text_gemini
from services.pdf_generator import generate_pdf
from utils.file_utils import save_uploaded_file, get_safe_filename, cleanup_old_videos
from models.video_model import create_video, update_video, get_all_videos, get_video
from config import ALLOWED_EXTENSIONS, MAX_PROCESSED_VIDEOS

logger = logging.getLogger(__name__)
video_bp = Blueprint("video", __name__)

PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "processed_videos")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@video_bp.route("/process", methods=["POST"])
def process_video():
    is_json = request.is_json
    url = None
    file_data = None
    filename = None

    if is_json:
        data = request.get_json()
        url = data.get("url")
    else:
        file_data = request.files.get("file")
        if file_data:
            filename = file_data.filename

    def generate_progress():
        folder_name = None
        try:
            yield f": {' ' * 1024}\n\n"
            yield f"data: {json.dumps({'step': 'init', 'percentage': 0, 'status': 'Connection established. Starting...'})}\n\n"

            video_folder = None
            audio_filename = None
            title = None
            
            def progress(step, pct, msg):
                return f"data: {json.dumps({'step': step, 'percentage': pct, 'status': msg})}\n\n"

            if is_json:
                if not url:
                    yield f"data: {json.dumps({'error': 'No URL provided'})}\n\n"
                    return
                
                from utils.file_utils import validate_youtube_url
                video_id = validate_youtube_url(url)
                if not video_id:
                    yield f"data: {json.dumps({'error': 'Invalid YouTube URL'})}\n\n"
                    return
                
                folder_name = f"yt_{video_id}"
                title = f"YouTube: {video_id}"
                video_folder = os.path.join(PROCESSED_DIR, folder_name)
                os.makedirs(video_folder, exist_ok=True)
                audio_filename = os.path.join(video_folder, "audio.mp3")

                create_video(folder_name, title, "youtube", url)

                if not os.path.exists(audio_filename):
                    yield progress("download", 5, "Downloading audio from YouTube...")
                    try:
                        download_audio(url, audio_filename)
                        if not os.path.exists(audio_filename):
                            raise Exception("Download completed but audio file not found")
                        yield progress("download", 20, "Audio downloaded successfully")
                    except Exception as e:
                        yield f"data: {json.dumps({'error': f'Download failed: {str(e)}'})}\n\n"
                        return
                else:
                    yield progress("download", 20, "Audio already cached")
            else:
                if not file_data:
                    yield f"data: {json.dumps({'error': 'No file uploaded'})}\n\n"
                    return
                
                if not allowed_file(filename):
                    yield f"data: {json.dumps({'error': 'Invalid file type'})}\n\n"
                    return
                
                safe_name = get_safe_filename(filename)
                folder_name = f"upload_{safe_name}_{int(time.time())}"
                title = safe_name
                video_folder = os.path.join(PROCESSED_DIR, folder_name)
                os.makedirs(video_folder, exist_ok=True)
                
                create_video(folder_name, title, "upload")
                yield progress("upload", 5, "Uploading file...")
                audio_filename = save_uploaded_file(file_data, video_folder)
                yield progress("upload", 20, "File uploaded successfully")

            # Verify audio file exists before transcription
            if not os.path.exists(audio_filename):
                yield f"data: {json.dumps({'error': 'Audio file not found for transcription'})}\n\n"
                return

            transcript_path = os.path.join(video_folder, "transcript.txt")
            if os.path.exists(transcript_path):
                yield progress("transcribe", 25, "Loading cached transcript...")
                with open(transcript_path, 'r', encoding='utf-8') as f:
                    transcript = f.read()
                yield progress("transcribe", 50, "Transcript loaded from cache")
            else:
                yield progress("transcribe", 25, "Transcribing audio (AI is listening)...")
                transcript = transcribe_audio_file(audio_filename)
                with open(transcript_path, 'w', encoding='utf-8') as f:
                    f.write(transcript)
                yield progress("transcribe", 50, "Transcription complete")

            summary_path = os.path.join(video_folder, "summary.txt")
            yield progress("summarize", 55, "Generating AI summary...")
            summary = summarize_text_gemini(transcript)
            with open(summary_path, 'w', encoding='utf-8') as f:
                f.write(summary)
            yield progress("summarize", 80, "Summary generated")

            pdf_path = os.path.join(video_folder, "report.pdf")
            yield progress("pdf", 85, "Generating PDF report...")
            video_meta = get_video(folder_name) or {}
            metadata = {
                "title":       video_meta.get("title", folder_name),
                "source_url":  video_meta.get("source_url", url if is_json else ""),
                "source_type": video_meta.get("source_type", "youtube" if is_json else "upload"),
                "created_at":  video_meta.get("created_at", ""),
                "save_dir":    video_folder,
            }
            generate_pdf(transcript, summary, pdf_path, metadata=metadata)
            yield progress("pdf", 95, "PDF report ready")

            file_size = os.path.getsize(audio_filename) if os.path.exists(audio_filename) else 0
            update_video(folder_name, status='completed', file_size=file_size)

            cleanup_old_videos(PROCESSED_DIR, MAX_PROCESSED_VIDEOS)

            yield progress("complete", 100, "Processing complete!")

            final_data = {
                "status": "Complete",
                "transcript": transcript,
                "summary": summary,
                "pdf_url": f"/download_pdf/{folder_name}",
                "video_folder": video_folder
            }
            yield f"data: COMPLETED:{json.dumps(final_data)}\n\n"

        except Exception as e:
            logger.error(f"Processing error: {str(e)}", exc_info=True)
            if folder_name:
                update_video(folder_name, status='failed')
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return Response(
        generate_progress(), 
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Transfer-Encoding': 'chunked',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )

@video_bp.route("/list_videos", methods=["GET"])
def list_videos():
    try:
        videos = get_all_videos()
        result = []
        
        for video in videos:
            folder_path = os.path.join(PROCESSED_DIR, video['folder_name'])
            summary_path = os.path.join(folder_path, "summary.txt")
            
            summary = "Processing..."
            if os.path.exists(summary_path):
                with open(summary_path, 'r', encoding='utf-8') as f:
                    summary = f.read()[:200] + "..."
            
            result.append({
                "id": video['folder_name'],
                "title": video['title'],
                "summary": summary,
                "created": int(time.mktime(time.strptime(video['created_at'], '%Y-%m-%d %H:%M:%S'))),
                "status": video['status'],
                "source_type": video['source_type']
            })
        
        return jsonify({"videos": result})
    except Exception as e:
        logger.error(f"List videos error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@video_bp.route("/get_video/<folder_name>", methods=["GET"])
def get_video_details(folder_name):
    try:
        safe_folder = os.path.basename(folder_name)
        folder_path = os.path.join(PROCESSED_DIR, safe_folder)
        
        if not os.path.exists(folder_path):
            return jsonify({"error": "Video not found"}), 404
        
        video = get_video(safe_folder)
        transcript_path = os.path.join(folder_path, "transcript.txt")
        summary_path = os.path.join(folder_path, "summary.txt")
        
        transcript = ""
        summary = ""
        
        if os.path.exists(transcript_path):
            with open(transcript_path, 'r', encoding='utf-8') as f:
                transcript = f.read()
        
        if os.path.exists(summary_path):
            with open(summary_path, 'r', encoding='utf-8') as f:
                summary = f.read()
        
        return jsonify({
            "transcript": transcript,
            "summary": summary,
            "pdf_url": f"/download_pdf/{safe_folder}",
            "video_folder": folder_path,
            "metadata": video
        })
    except Exception as e:
        logger.error(f"Get video error: {str(e)}")
        return jsonify({"error": str(e)}), 500
