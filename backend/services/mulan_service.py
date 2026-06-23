import librosa
import torch
from muq import MuQMuLan


class MulanService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = MuQMuLan.from_pretrained('OpenMuQ/MuQ-MuLan-large')
        self.model = self.model.to(self.device)
        self.model.eval()

    def embed_text(self, text: str) -> list[float]:
        with torch.no_grad():
            embedding = self.model(texts=[text])
            if isinstance(embedding, torch.Tensor):
                embedding = embedding.cpu().numpy()
        return embedding[0].tolist()

    def embed_audio(self, audio_path: str) -> list[float]:
        with torch.no_grad():
            y, _ = librosa.load(audio_path, sr=24000)
            wav_tensor = torch.tensor(y, dtype=torch.float32).unsqueeze(0).to(self.device)
            embedding = self.model(wavs=wav_tensor)
            if isinstance(embedding, torch.Tensor):
                embedding = embedding.cpu().numpy()
        return embedding[0].tolist()


mulan_service = MulanService()

