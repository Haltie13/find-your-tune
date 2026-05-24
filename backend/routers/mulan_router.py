import os
import shutil
from fastapi import APIRouter, File, UploadFile, HTTPException, Query
from pydantic import BaseModel
from services.mulan_service import mulan_service
from services.qdrant_service import qdrant_service

router = APIRouter(tags=['mulan'])


class TextRequest(BaseModel):
    text: str


@router.post('/embed/text')
async def embed_text(request: TextRequest):
    try:
        embedding = mulan_service.embed_text(request.text)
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


@router.get('/search')
async def search(query: str = Query(...), limit: int = Query(5)):
    try:
        vector = mulan_service.embed_text(query)
        points = qdrant_service.search(vector, limit=limit)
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


@router.post('/search/audio')
async def search_audio(file: UploadFile = File(...), limit: int = 5):
    temp_path = f'temp_search_{file.filename}'
    try:
        with open(temp_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
        vector = mulan_service.embed_audio(temp_path)
        points = qdrant_service.search(vector, limit=limit)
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
        if os.path.exists(temp_path):
            os.remove(temp_path)


