import numpy as np
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from google import genai
from config import GEMINI_API_KEY

# Initialize models
client = genai.Client(api_key=GEMINI_API_KEY)
# This model is small and fast for CPU embedding
embedder = SentenceTransformer('paraphrase-MiniLM-L3-v2')
MODEL_NAME = "gemini-3.1-flash-lite"

def chunk_text(text, max_tokens=100):
    words = text.split()
    return [" ".join(words[i:i + max_tokens]) for i in range(0, len(words), max_tokens)]

def answer_question_gemini(transcript, question, folder=None):
    """
    Answers questions using RAG. If a folder is provided, it caches 
    embeddings to make subsequent questions instant.
    """
    chunks = chunk_text(transcript)
    embeddings_path = None
    
    if folder:
        embeddings_path = os.path.join(folder, "embeddings.npy")

    # 1. Load or Create Embeddings
    if embeddings_path and os.path.exists(embeddings_path):
        # Instant load from disk
        chunk_embeddings = np.load(embeddings_path)
    else:
        # Calculate embeddings (takes a few seconds)
        chunk_embeddings = embedder.encode(chunks)
        if embeddings_path:
            np.save(embeddings_path, chunk_embeddings)
    
    # 2. Embed the user's question
    q_embed = embedder.encode([question])
    
    # 3. Find the top 3 most relevant chunks using Cosine Similarity
    scores = cosine_similarity(q_embed, chunk_embeddings)[0]
    top_indices = scores.argsort()[-3:][::-1] # Get indices of top 3 scores
    relevant_context = "\n\n".join([chunks[idx] for idx in top_indices])
    
    # 4. Formulate the focused prompt for Gemini
    prompt = f"""
    You are an AI assistant analyzing a video transcript. 
    Below are the most relevant parts of the transcript for the user's question.
    
    Relevant Context:
    {relevant_context}
    
    User Question: {question}
    
    Instructions: Provide a detailed answer based ONLY on the context provided. 
    If the answer isn't in the context, say you don't have enough information.
    """
    
    # 5. Get answer from Gemini
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"QA Engine Error: {e}")
        raise