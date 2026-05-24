from typing import Any, Dict, List, Optional

import requests

from core.config import settings
from utils.text_utils import normalize_text


class DeezerClient:
    def __init__(self, timeout: int = None):
        self.session = requests.Session()
        self.timeout = timeout if timeout is not None else settings.DEFAULT_TIMEOUT

    def search_tracks(
        self, artist: str, title: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        query = f'{artist} {title}'.strip()
        resp = self.session.get(
            f'{settings.DEEZER_BASE}/search',
            params={'q': query, 'limit': limit},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get('data', [])

    def get_track(self, track_id: int) -> Dict[str, Any]:
        resp = self.session.get(
            f'{settings.DEEZER_BASE}/track/{track_id}',
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def get_album(self, album_id: int) -> Dict[str, Any]:
        resp = self.session.get(
            f'{settings.DEEZER_BASE}/album/{album_id}',
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def choose_best_match(
        self, artist: str, title: str, candidates: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        if not candidates:
            return None

        target_artist = normalize_text(artist)
        target_title = normalize_text(title)

        def score(item: Dict[str, Any]) -> int:
            score_val = 0
            cand_artist = normalize_text(item.get('artist', {}).get('name', ''))
            cand_title = normalize_text(item.get('title', ''))

            if cand_artist == target_artist:
                score_val += 3
            elif target_artist in cand_artist or cand_artist in target_artist:
                score_val += 2

            if cand_title == target_title:
                score_val += 4
            elif target_title in cand_title or cand_title in target_title:
                score_val += 2

            if item.get('preview'):
                score_val += 1

            return score_val

        return sorted(candidates, key=score, reverse=True)[0]

    def get_chart_tracks(
        self, genre_id: int = 0, limit: int = 50, index: int = 0
    ) -> List[Dict[str, Any]]:
        resp = self.session.get(
            f'{settings.DEEZER_BASE}/chart/{genre_id}/tracks',
            params={'index': index, 'limit': limit},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get('data', [])

