from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

# 1. Inicjalizacja aplikacji FastAPI
app = FastAPI(title="TuneFinder Embedding API")

# 2. Ładowanie modelu z Hugging Face
# Uwaga: Pierwsze uruchomienie zajmie trochę czasu, bo model musi się pobrać.
# Możesz tu użyć swojego docelowego modelu np. 'Llama-text-embed-v2' (jeśli jest publiczny/dostępny)
# Do szybkich testów polecam lekki model: 'sentence-transformers/all-MiniLM-L6-v2'
# Jeżeli szukacie czegoś większego i wielojęzycznego (bliżej 1B): 'BAAI/bge-m3'

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
print(f"Trwa ładowanie modelu: {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)
print("Model załadowany pomyślnie!")

# 3. Definicja struktury zapytania (wsadu od użytkownika)
class QueryRequest(BaseModel):
    text: str

# 4. Definicja endpointu /embed
@app.post("/embed")
def generate_embedding(request: QueryRequest):
    # Generowanie wektora dla przekazanego tekstu
    # Konwertujemy wynik z numpy array na standardową listę w Pythonie, 
    # aby FastAPI mogło to zwrócić jako JSON
    vector = model.encode(request.text).tolist()
    
    return {
        "text": request.text,
        "vector_length": len(vector),
        "embedding": vector
    }