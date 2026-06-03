import os
import uuid
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchAny, Prefetch, FormulaQuery, MultExpression, SumExpression

class QdrantService:
    def __init__(self):
        host = os.getenv('QDRANT_HOST', 'localhost')
        port = int(os.getenv('QDRANT_PORT', 6333))
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = 'music_tracks'
        self._ensure_collection()

    def _ensure_collection(self):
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
                    "nomic_lyrics": VectorParams(size=768, distance=Distance.COSINE),
                },
            )

    def _filter_genres(self, genres: list[str]):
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

    def upsert_track(self, track_id: str, vectors: dict[str, list[float]], payload: dict):
        try:
            point_id = int(track_id)
        except ValueError:
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, track_id))

        point = PointStruct(id=point_id, vector=vectors, payload=payload)
        self.client.upsert(collection_name=self.collection_name, points=[point])

    def search(self, vector: list[float], limit: int = 5, genres: list[str] = None, vector_name: str = 'audio'):
        query_filter = self._filter_genres(genres)
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            using=vector_name,
            limit=limit,
            query_filter=query_filter
        )
        return response.points

    def search_rrf(self, queries: dict[str, list[float]], weights: dict[str, float] = None, limit: int = 5, genres: list[str] = None):
        query_filter = self._filter_genres(genres)
        prefetch = []
        logits_weights = []
        for vector_name, vector in queries.items():
            prefetch.append(
                Prefetch(
                    query=vector,
                    using=vector_name,
                    limit=max(limit * 3, 50),
                    filter=query_filter
                )
            )
            w = weights.get(vector_name, 1.0) if weights else 1.0
            logits_weights.append(w)

        queries_weights = self._soft_max(logits_weights)

        weighted_formula = FormulaQuery(
            formula=SumExpression(
                sum=[
                    MultExpression(mult=[weight, f"$score[{i}]"]) for i, weight in enumerate(queries_weights)
                ]
            )
        )
        
        response = self.client.query_points(
            collection_name=self.collection_name,
            prefetch=prefetch,
            query=weighted_formula,
            limit=limit,
            query_filter=query_filter
        )
        return response.points

    def _soft_max(self, logits: list[float]) -> list[float]:
        import math
        max_logit = max(logits)
        exp_logits = [math.exp(x - max_logit) for x in logits]
        
        sum_exp_logits = sum(exp_logits)
        
        probabilities = [exp_x / sum_exp_logits for exp_x in exp_logits]
        
        return probabilities


qdrant_service = QdrantService()

