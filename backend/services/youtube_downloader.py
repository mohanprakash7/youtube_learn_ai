from yt_dlp import YoutubeDL
import os

class MyLogger:
    """Class to catch yt-dlp messages and print them to the terminal"""
    def debug(self, msg):
        if msg.startswith('[download]'):
            print(msg)
    def warning(self, msg):
        print(f"WARNING: {msg}")
    def error(self, msg):
        print(f"ERROR: {msg}")

def download_audio(url, output_path):
    """
    Downloads audio from YouTube with proper error handling.
    """
    print(f"Starting download for: {url}")
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    base_path = output_path.replace('.mp3', '')
    
    options = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': base_path + '.%(ext)s',
        'quiet': True,
        'no_warnings': True,
        'socket_timeout': 30,
        'retries': 2,
        'fragment_retries': 2,
        'extractor_retries': 2,
        'nocheckcertificate': True,
    }
    
    try:
        with YoutubeDL(options) as ydl:
            ydl.download([url])
        
        # Check for the downloaded file
        final_file = base_path + ".mp3"
        if os.path.exists(final_file) and os.path.getsize(final_file) > 0:
            print(f"Download successful: {final_file}")
            return final_file
        
        # Check for other formats
        for ext in ['.m4a', '.webm', '.mp4']:
            test_file = base_path + ext
            if os.path.exists(test_file) and os.path.getsize(test_file) > 0:
                print(f"Download successful: {test_file}")
                return test_file
        
        raise Exception("No valid audio file was created")
        
    except Exception as e:
        error_msg = str(e)
        print(f"Download failed: {error_msg}")
        raise Exception(f"YouTube download failed: {error_msg}")