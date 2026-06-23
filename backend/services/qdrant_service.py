import os
import uuid
from dataclasses import dataclass
from typing import Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchAny, HasIdCondition, Prefetch, RrfQuery, Rrf


@dataclass
class ScoredPoint:
    id: Any
    score: float
    payload: dict[str, Any]


class QdrantService:
    def __init__(self) -> None:
        host = os.getenv('QDRANT_HOST', 'localhost')
        port = int(os.getenv('QDRANT_PORT', 6333))
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = 'music_tracks'
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        if exists:
            info = self.client.get_collection(self.collection_name)
            vectors_config = info.config.params.vectors
            is_named = isinstance(vectors_config, dict)
            for vector_confing in ['audio', 'text', 'nomic_lyrics']:
                if not is_named or vector_confing not in vectors_config:
                    self.client.delete_collection(self.collection_name)
                    exists = False
                    break
            else:
                audio_config = vectors_config.get('audio')
                audio_size = getattr(audio_config, 'size', None) if audio_config else None
                if audio_size != 512:
                    self.client.delete_collection(self.collection_name)
                    exists = False

        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config={
                    'audio': VectorParams(size=512, distance=Distance.COSINE),
                    'text': VectorParams(size=512, distance=Distance.COSINE),
                    'nomic_lyrics': VectorParams(size=768, distance=Distance.COSINE),
                },
            )

    def _filter_genres(self, genres: Optional[list[str]]) -> Optional[Filter]:
        if genres:
            return Filter(
                must=[
                    FieldCondition(
                        key='genre',
                        match=MatchAny(any=genres)
                    )
                ]
            )
        return None

    def upsert_track(self, track_id: str, vectors: dict[str, list[float]], payload: dict[str, Any]) -> None:
        try:
            point_id = int(track_id)
        except ValueError:
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, track_id))

        point = PointStruct(id=point_id, vector=vectors, payload=payload)
        self.client.upsert(collection_name=self.collection_name, points=[point])

    def search(self, vector: list[float], limit: int = 5, genres: Optional[list[str]] = None, vector_name: str = 'audio') -> list[Any]:
        query_filter = self._filter_genres(genres)
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            using=vector_name,
            limit=limit,
            query_filter=query_filter
        )
        return response.points

    def search_rrf(self, queries: dict[str, list[float]], limit: int = 5, genres: Optional[list[str]] = None) -> list[Any]:
        query_filter = self._filter_genres(genres)
        prefetch = []
        for vector_name, vector in queries.items():
            prefetch.append(
                Prefetch(
                    query=vector,
                    using=vector_name,
                    limit=max(limit * 3, 50),
                    filter=query_filter
                )
            )
        response = self.client.query_points(
            collection_name=self.collection_name,
            prefetch=prefetch,
            query=RrfQuery(rrf=Rrf()),
            limit=limit,
            query_filter=query_filter
        )
        return response.points

    def get_cosine_scores(self, vector: list[float], point_ids: list[Any], vector_name: str = 'audio') -> dict[Any, float]:
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            using=vector_name,
            query_filter=Filter(must=[HasIdCondition(has_id=point_ids)]),
            limit=len(point_ids)
        )
        return {p.id: p.score for p in response.points}

    def search_combined(self, queries: dict[str, list[float]], limit: int = 5, genres: Optional[list[str]] = None) -> list[ScoredPoint]:
        query_filter = self._filter_genres(genres)
        score_map: dict[Any, list[float]] = {}
        payload_map: dict[Any, dict[str, Any]] = {}

        for vector_name, vector in queries.items():
            response = self.client.query_points(
                collection_name=self.collection_name,
                query=vector,
                using=vector_name,
                limit=max(limit * 3, 50),
                query_filter=query_filter,
            )
            for point in response.points:
                if point.id not in score_map:
                    score_map[point.id] = []
                    payload_map[point.id] = point.payload or {}
                score_map[point.id].append(point.score)

        ranked = sorted(
            score_map.items(),
            key=lambda x: sum(x[1]) / len(x[1]),
            reverse=True
        )[:limit]

        return [
            ScoredPoint(id=pid, score=sum(scores) / len(scores), payload=payload_map[pid])
            for pid, scores in ranked
        ]


qdrant_service = QdrantService()
