from typing import Optional

import requests

from core.config import settings


class LyricsClient:
    def __init__(self, timeout: int = None):
        self.session = requests.Session()
        self.timeout = timeout if timeout is not None else settings.DEFAULT_TIMEOUT

    def get_lyrics(self, artist: str, title: str) -> Optional[str]:
        resp = self.session.get(
            f'{settings.LYRICS_BASE}/{artist}/{title}',
            timeout=self.timeout,
        )

        if resp.status_code == 404:
            return None

        resp.raise_for_status()
        data = resp.json()
        lyrics = data.get('lyrics')
        if not lyrics:
            return None
        return lyrics.strip()
