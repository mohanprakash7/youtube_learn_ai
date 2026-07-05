from google import genai
from config import GEMINI_API_KEY

# Initialize with stable V1 to avoid 404 errors
client = genai.Client(api_key=GEMINI_API_KEY)

# Using the 2.0-flash model confirmed by your 'find_models' test
MODEL_NAME = "gemini-3.1-flash-lite"

def summarize_text_gemini(text):
    if not text or len(text.strip()) < 10:
        return "The transcript is too short to summarize."
        
    # Improved prompt for a high-quality executive summary
    prompt = (
        "You are a professional scribe. Please provide a high-quality summary of the following "
        "video transcript. Use the following structure:\n\n"
        "1. Executive Overview (2-3 sentences)\n"
        "2. Key Takeaways (Bulleted list)\n"
        "3. Conclusion or Action Items (if applicable)\n\n"
        f"Transcript:\n{text}"
    )
        
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Summarizer Error: {e}")
        raise