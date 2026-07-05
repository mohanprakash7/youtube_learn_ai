import os
import re
import shutil
import time
from werkzeug.utils import secure_filename

def validate_youtube_url(url):
    """Validate YouTube URL and extract video ID"""
    if not url or not isinstance(url, str):
        return None
    
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/embed\/([a-zA-Z0-9_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_safe_filename(title):
    """Cleans a string to make it safe for folder and file names on Windows/Linux."""
    clean = re.sub(r'[\\/*?:"<>|]', "", title)
    clean = re.sub(r'\s+', "_", clean)
    clean = re.sub(r'_+', "_", clean)
    words = clean.strip("_").split("_")
    short_name = "_".join(words[:3]) if len(words) >= 3 else "_".join(words)
    return short_name.lower()[:30]

def save_uploaded_file(file, video_folder):
    """Saves uploaded file securely"""
    if not os.path.exists(video_folder):
        os.makedirs(video_folder)
    filename = secure_filename(file.filename)
    file_path = os.path.join(video_folder, filename)
    file.save(file_path)
    return file_path

def cleanup_old_videos(processed_dir, max_videos=50):
    """Remove oldest processed videos when limit is exceeded"""
    try:
        from models.video_model import delete_video
        folders = [os.path.join(processed_dir, d) for d in os.listdir(processed_dir) 
                   if os.path.isdir(os.path.join(processed_dir, d))]
        
        if len(folders) <= max_videos:
            return
        
        folders_with_time = [(f, os.path.getmtime(f)) for f in folders]
        folders_with_time.sort(key=lambda x: x[1])
        
        to_delete = folders_with_time[:len(folders) - max_videos]
        for folder, _ in to_delete:
            folder_name = os.path.basename(folder)
            delete_video(folder_name)
            shutil.rmtree(folder, ignore_errors=True)
    except Exception as e:
        print(f"Cleanup error: {e}")