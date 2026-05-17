from typing import Optional

import requests

from config import LYRICS_BASE, DEFAULT_TIMEOUT


class LyricsClient:
    def __init__(self, timeout: int = DEFAULT_TIMEOUT):
        self.session = requests.Session()
        self.timeout = timeout

    def get_lyrics(self, artist: str, title: str) -> Optional[str]:
        resp = self.session.get(
            f"{LYRICS_BASE}/{artist}/{title}",
            timeout=self.timeout,
        )

        if resp.status_code == 404:
            return None

        resp.raise_for_status()
        data = resp.json()
        lyrics = data.get("lyrics")
        if not lyrics:
            return None
        return lyrics.strip()