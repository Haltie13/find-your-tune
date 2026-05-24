import re
from typing import Optional


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'\(.*?\)|\[.*?\]', '', text)
    text = re.sub(r'[^a-z0-9а-яё\s]+', ' ', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_year(release_date: Optional[str]) -> Optional[int]:
    if not release_date:
        return None
    match = re.match(r'(\d{4})', release_date)
    return int(match.group(1)) if match else None


def sanitize_filename(text: str) -> str:
    text = text.strip()
    text = re.sub(r'[<>:"/\\|?*]+', '_', text)
    text = re.sub(r'\s+', '_', text)
    return text[:150]
