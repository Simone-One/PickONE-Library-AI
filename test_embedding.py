import requests
import numpy as np

OLLAMA_URL = "http://localhost:11434/api"
EMBEDDING_MODEL = "qwen3-embedding:4b"  # ← CORRETTO: modello per embedding
LLM_MODEL = "gemma3:4b"

def genera_embedding(testo):
    """
    Genera embedding REALI usando EmbeddingGemma tramite Ollama
    """
    try:
        print(f"  → Generando embedding per: {testo[:50]}...")

        response = requests.post(
            f"{OLLAMA_URL}/embed",
            json={
                "model": EMBEDDING_MODEL,
                "input": testo
            },
            timeout=30
        )

        if response.status_code == 200:
            embedding = np.array(response.json()["embeddings"][0])
            print(f"    ✓ Embedding generato: {len(embedding)} dimensioni")
            return embedding
        else:
            print(f"    ✗ Errore HTTP {response.status_code}: {response.text}")
            return None

    except requests.exceptions.ConnectionError:
        print("    ❌ ERRORE: Non riesco a connettermi a Ollama!")
        print("    Assicurati che Ollama sia avviato: ollama serve")
        return None
    except Exception as e:
        print(f"    ❌ Errore inatteso: {e}")
        return None
    
def cosine_similarity(vec1, vec2):
    """Calcola similarità del coseno tra due vettori"""
    if vec1 is None or vec2 is None:
        return 0.0
    dot = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(dot / (norm1 * norm2))

if __name__ == "__main__":
    testo1 = "I colori del cielo si sfumano al tramonto"
    testo2 = "I colori del cielo si sfumano al tramonto"
    embedding1 = genera_embedding(testo1)
    embedding2 = genera_embedding(testo2)
    valore_similarità = cosine_similarity(embedding1, embedding2)
    print("Le frasi sono compatibili per il", round(valore_similarità * 100),"%")