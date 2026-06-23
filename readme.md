# Find Your Tune

A music search engine that  understands what you mean. Describe a vibe, a mood, or a genre in plain text and it'll find tracks that match  or drop in an audio file and it'll find songs that sound similar.

## Authors
- Jakub Mikołajczyk
- Antoni Perakhod
- Piotr Pączek
- Piotr Peca

## Requirements

- Docker
- Docker Compose

That's it for running the app. If you want to develop outside of Docker, you'll also need Node.js (frontend) and Python 3.11 with [uv](https://github.com/astral-sh/uv) (backend).

## Getting started

```bash
docker compose up --build
```

The frontend will be available at `http://localhost:5173` and the backend at `http://localhost:8000`. The ML models are loaded on startup, so the first request will be slow.

## Populating the database

After the stack is running, seed the Qdrant database with tracks from the Deezer charts:

```bash
docker compose exec backend uv run python utils/populate_db.py
```

This fetches track metadata, downloads 30-second audio previews and cover images, pulls lyrics, generates embeddings for all three vectors, and upserts everything into Qdrant. It'll take a while depending on how many tracks you're seeding.

## Features

### Semantic search

Type a description — a mood, a feeling, a situation — and the search returns tracks that fit the vibe. It's not keyword matching; it uses cross-modal embeddings to understand the meaning behind your query and finds music that matches it.

### Audio similarity search

Upload an `.mp3` file and the app will find songs from the database that sound like it. Useful when you have a track in mind but can't describe it in words.

### Previews and album covers

Search results include 30-second audio previews you can play directly in the browser, along with album cover art. No need to leave the app to get a feel for a track.

## Models

The app uses two models under the hood:

- **[OpenMuQ/MuQ-MuLan-large](https://huggingface.co/OpenMuQ/MuQ-MuLan-large)** — a cross-modal model that produces 512-dimensional embeddings for both text and audio. This is what powers the vibe/mood search and audio similarity search.
- **[nomic-ai/nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)** — a text embedding model that produces 768-dimensional vectors. Used for semantic lyric search, so queries that match lyric content are also surfaced in results.

Results from all relevant vectors are fused using Reciprocal Rank Fusion before being returned.
