from repositories.song_repository import LocalSongRepository
from services.mulan_service import MulanService

repo = LocalSongRepository()
data_dir = repo.data_dir
mulan = MulanService()

embedding = mulan.embed_audio(data_dir / 'media/previews/540175.mp3')
print(len(embedding))

