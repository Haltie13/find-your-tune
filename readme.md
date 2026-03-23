# Music Semantic Search

This project is a semantic search engine that finds music based on contextual meaning and moods using the **Last.fm API** to fetch top global tracks, genres, and release years.  

The core tech stack consists of **Python** for data processing, **Pinecone** as the vector database, and the **Llama-text-embed-v2** model for natural language understanding. Each song is transformed into a rich text string containing the title, artist, year, and up to 10 community tags. These strings are automatically converted into high-dimensional vectors within Pinecone to enable deep, non-keyword-based retrieval.  

The final architecture will feature a **React** frontend connected to a Python backend to provide a seamless user search experience.