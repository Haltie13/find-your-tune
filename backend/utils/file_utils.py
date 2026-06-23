import json
from pathlib import Path
from typing import Any, Dict, Optional

import requests

from core.config import settings
from utils.text_utils import sanitize_filename


def append_jsonl(record: Dict[str, Any], output_file: str) -> None:
    path = Path(output_file)
    with path.open('a', encoding='utf-8') as file:
        file.write(json.dumps(record, ensure_ascii=False) + '\n')


def download_preview(
    preview_url: Optional[str],
    artist: str,
    title: str,
    track_id: Any,
) -> Optional[str]:
    if not preview_url:
        return None

    previews_dir = Path(settings.PREVIEWS_DIR)
    previews_dir.mkdir(parents=True, exist_ok=True)

    filename = (
        f'{sanitize_filename(artist)} - {sanitize_filename(title)} - {track_id}.mp3'
    )
    filepath = previews_dir / filename

    if filepath.exists():
        return str(filepath)

    resp = requests.get(preview_url, timeout=settings.PREVIEW_TIMEOUT)
    resp.raise_for_status()
    filepath.write_bytes(resp.content)

    return str(filepath)
