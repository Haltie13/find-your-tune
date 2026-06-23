from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests
from core.config import settings


class SongRepository(ABC):
    @abstractmethod
    def save(self, record: Dict[str, Any]) -> None:
        pass

    @abstractmethod
    def get_by_id(self, track_id: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def list_all(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def exists(self, track_id: str) -> bool:
        pass

    @abstractmethod
    def save_cover_image(self, track_id: str, url: str) -> Optional[str]:
        pass

    @abstractmethod
    def save_preview_audio(self, track_id: str, url: str) -> Optional[str]:
        pass


class LocalSongRepository(SongRepository):
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or settings.DATA_DIR)
        self.songs_dir = self.data_dir / 'songs'
        self.covers_dir = self.data_dir / 'media' / 'covers'
        self.previews_dir = self.data_dir / 'media' / 'previews'

        self.songs_dir.mkdir(parents=True, exist_ok=True)
        self.covers_dir.mkdir(parents=True, exist_ok=True)
        self.previews_dir.mkdir(parents=True, exist_ok=True)

    def _get_song_path(self, track_id: str) -> Path:
        return self.songs_dir / f'{track_id}.json'

    def save(self, record: Dict[str, Any]) -> None:
        track_id = str(record['deezer_track_id'])
        path = self._get_song_path(track_id)
        with path.open('w', encoding='utf-8') as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

    def get_by_id(self, track_id: str) -> Optional[Dict[str, Any]]:
        path = self._get_song_path(str(track_id))
        if not path.exists():
            return None
        with path.open('r', encoding='utf-8') as f:
            return json.load(f)

    def list_all(self) -> List[Dict[str, Any]]:
        songs = []
        for file in self.songs_dir.glob('*.json'):
            try:
                with file.open('r', encoding='utf-8') as f:
                    songs.append(json.load(f))
            except Exception:
                continue
        return songs

    def exists(self, track_id: str) -> bool:
        return self._get_song_path(str(track_id)).exists()

    def save_cover_image(self, track_id: str, url: str) -> Optional[str]:
        if not url:
            return None
        filepath = self.covers_dir / f'{track_id}.jpg'
        if filepath.exists():
            return str(filepath.relative_to(self.data_dir))

        try:
            resp = requests.get(url, timeout=settings.DEFAULT_TIMEOUT)
            resp.raise_for_status()
            filepath.write_bytes(resp.content)
            return str(filepath.relative_to(self.data_dir))
        except Exception:
            return None

    def save_preview_audio(self, track_id: str, url: str) -> Optional[str]:
        if not url:
            return None
        filepath = self.previews_dir / f'{track_id}.mp3'
        if filepath.exists():
            return str(filepath.relative_to(self.data_dir))

        try:
            resp = requests.get(url, timeout=settings.PREVIEW_TIMEOUT)
            resp.raise_for_status()
            filepath.write_bytes(resp.content)
            return str(filepath.relative_to(self.data_dir))
        except Exception:
            return None
