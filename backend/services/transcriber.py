import whisper
import os
import torch

# We will load the model inside the function or use a check to ensure
# it doesn't block the Flask initialization.
_model = None

def get_model():
    global _model
    if _model is None:
        print("Loading Whisper 'tiny' model into memory...")
        # Check if GPU is available, else use CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = whisper.load_model("tiny", device=device)
    return _model

def transcribe_audio_file(file_path):
    """
    Transcribes audio with error handling and resource check.
    """
    if not os.path.exists(file_path):
        print(f"Transcriber Error: {file_path} not found.")
        return "Error: Audio file not found."
    
    try:
        model = get_model()
        
        print(f"Starting transcription for: {file_path}")
        
        # We use fp16=False for better compatibility on laptops (prevents CPU hangs)
        result = model.transcribe(file_path, fp16=False, verbose=False)
        
        transcript = result.get("text", "").strip()
        
        if not transcript:
            return "Transcription produced no text."
            
        return transcript

    except Exception as e:
        print(f"Whisper Transcription Error: {str(e)}")
        raise e