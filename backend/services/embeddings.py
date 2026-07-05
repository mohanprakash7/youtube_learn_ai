from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("paraphrase-MiniLM-L3-v2")

def embed_chunks(chunks, path):
    embeddings = model.encode(chunks)
    np.save(path, embeddings)
    return embeddings
