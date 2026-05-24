import os
import uuid
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct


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
            size = getattr(vectors_config, 'size', None)
            if size != 512:
                self.client.delete_collection(self.collection_name)
                exists = False

        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=512, distance=Distance.COSINE),
            )


    def upsert_track(self, track_id: str, vector: list[float], payload: dict):
        try:
            point_id = int(track_id)
        except ValueError:
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, track_id))

        point = PointStruct(id=point_id, vector=vector, payload=payload)
        self.client.upsert(collection_name=self.collection_name, points=[point])

    def search(self, vector: list[float], limit: int = 5):
        response = self.client.query_points(
            collection_name=self.collection_name, query=vector, limit=limit
        )
        return response.points


qdrant_service = QdrantService()

