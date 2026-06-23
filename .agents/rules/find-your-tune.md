---
trigger: always_on
---

# Project Context
This is a containerized music recommendation system. The backend is built with Python and FastAPI. It relies on a multi-vector Qdrant database to store and search both audio and text features.

## AI & Embedding Models
We use a dual-model architecture. Do not mix their use cases:
1. **MuLAN (Multimodal):** Used strictly for cross-modal search (Text-to-Audio, Audio-to-Audio). It maps general text "vibes" to acoustic properties.
2. **Nomic v1.5 (Text-only):** The `nomic-embed-text-v1.5` model is used strictly for deep semantic lyric-to-lyric search. It runs locally via `sentence-transformers` and `einops`.

## Qdrant Database Rules
All Qdrant interactions MUST use named vectors. Never use the default unnamed vector.
The valid vector names and their dimensions are:
- `mulan_audio` (Distance: COSINE)
- `mulan_text` (Distance: COSINE)
- `nomic_lyrics` (Distance: COSINE)

When querying Qdrant via the Python client, always specify the `vector_name` parameter in the `search()` method.

## Nomic Processing Rules
When interacting with `nomic_service`, you MUST prefix the text based on the operation. Never pass raw text directly to the Nomic model:
- When storing/indexing lyrics in Qdrant, prepend the string with `search_document: `
- When processing a user's search query, prepend the string with `search_query: `

## FastAPI & Python Coding Standards
- **Typing:** Use strict Python type hints for all function arguments and return types. 
- **Pydantic:** Use Pydantic models for all incoming request bodies.
- **Async:** Use `async def` for all endpoint definitions.
- **File Handling:** When accepting `UploadFile`, write it to a temporary file, process the embedding, and ALWAYS wrap the cleanup (deletion of the temp file) in a `finally` block to prevent Docker storage leaks.

## Docker Dependencies
If you suggest importing a new library for data manipulation or machine learning, you must also remind the user to add it to `requirements.txt` and rebuild the backend Docker image.

## Style
Do not create doc strings and comments.