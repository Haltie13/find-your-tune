import os
import shutil
from typing import Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Query, Form
from pydantic import BaseModel
from services.mulan_service import mulan_service
from services.nolan_service import nolan_service
from services.qdrant_service import qdrant_service

router = APIRouter(tags=['embedding'])


class TextRequest(BaseModel):
    text: str


@router.post('/embed/text')
async def embed_text(request: TextRequest):
    try:
        embedding = mulan_service.embed_text(request.text)
        return {'vector': embedding}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post('/embed/lyrics')
async def embed_lyrics(request: TextRequest):
    try:
        embedding = nolan_service.embed_text(request.text)
        return {'vector': embedding}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post('/embed/audio')
async def embed_audio(file: UploadFile = File(...)):
    temp_path = f'temp_{file.filename}'
    try:
        with open(temp_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
        embedding = mulan_service.embed_audio(temp_path)
        return {'vector': embedding}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.post('/search')
async def search(
    query: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    limit: int = Query(5),
    genres: list[str] = Query(None)
):
    if not query and not file:
        raise HTTPException(status_code=400, detail="Either 'query' or 'file' must be provided")

    temp_path = None
    try:
        queries = {}
        if file and query:
            temp_path = f'temp_search_{file.filename}'
            with open(temp_path, 'wb') as buffer:
                shutil.copyfileobj(file.file, buffer)

            vector_audio = mulan_service.embed_audio(temp_path)
            vector_text = mulan_service.embed_text(query)
            prefixed_query = f'search_query: {query}'
            vector_lyrics = nolan_service.embed_text(prefixed_query)

            queries['audio'] = vector_audio
            queries['text'] = vector_text
            queries['nomic_lyrics'] = vector_lyrics
        elif file:
            temp_path = f'temp_search_{file.filename}'
            with open(temp_path, 'wb') as buffer:
                shutil.copyfileobj(file.file, buffer)

            vector_audio = mulan_service.embed_audio(temp_path)
            queries['audio'] = vector_audio
            queries['text'] = vector_audio
        else:
            vector_text = mulan_service.embed_text(query)
            prefixed_query = f'search_query: {query}'
            vector_lyrics = nolan_service.embed_text(prefixed_query)

            queries['audio'] = vector_text
            queries['text'] = vector_text
            queries['nomic_lyrics'] = vector_lyrics

        weights = {
            'audio': 1.1,
            'text': 0.8,
            'nomic_lyrics': 1.2
        }

        points = qdrant_service.search_rrf(queries, weights=weights, limit=limit, genres=genres)
        results = []
        for point in points:
            payload = point.payload
            results.append({
                'track_id': str(point.id),
                'title': payload.get('title'),
                'artist': payload.get('artist'),
                'album': payload.get('album'),
                'preview_url': f'/{payload.get("preview_url")}' if payload.get('preview_url') else None,
                'cover_url': f'/{payload.get("cover_url")}' if payload.get('cover_url') else None,
                'genre': payload.get('genre', []),
                'year': payload.get('year'),
                'bpm': payload.get('bpm'),
                'duration_sec': payload.get('duration_sec'),
                'similarity_score': point.score
            })
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


