import torch
from sentence_transformers import SentenceTransformer


class NolanService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = SentenceTransformer('nomic-ai/nomic-embed-text-v1.5', trust_remote_code=True)
        self.model = self.model.to(self.device)
        self.model.eval()

    def embed_text(self, text: str) -> list[float]:
        with torch.no_grad():
            embedding = self.model.encode([text], convert_to_tensor=True)
            if isinstance(embedding, torch.Tensor):
                embedding = embedding.cpu().numpy()
        return embedding[0].tolist()


nolan_service = NolanService()
