from typing import Any, Dict, List, Optional

import requests

from clients.deezer_client import DeezerClient
from clients.lyrics_client import LyricsClient
from utils.file_utils import download_preview
from utils.text_utils import extract_year


def extract_genres_from_album(album_data: Dict[str, Any]) -> List[str]:
    genres_block = album_data.get("genres", {})
    genres = genres_block.get("data", []) if isinstance(genres_block, dict) else []
    return [genre.get("name") for genre in genres if genre.get("name")]


def guess_description(
    track_data: Dict[str, Any],
    album_data: Optional[Dict[str, Any]],
) -> Optional[str]:
    parts = []

    artist = track_data.get("artist", {}).get("name")
    album = track_data.get("album", {}).get("title")
    duration = track_data.get("duration")
    bpm = track_data.get("bpm")

    if artist:
        parts.append(f"Artist: {artist}")
    if album:
        parts.append(f"Album: {album}")
    if duration:
        parts.append(f"Duration: {duration}s")
    if bpm:
        parts.append(f"BPM: {bpm}")

    genres = extract_genres_from_album(album_data or {})
    if genres:
        parts.append("Genres: " + ", ".join(genres))

    return " | ".join(parts) if parts else None


def build_record(
    track_data: Dict[str, Any],
    lyrics: Optional[str],
    album_data: Optional[Dict[str, Any]],
    local_preview_path: Optional[str],
) -> Dict[str, Any]:
    artist_name = track_data.get("artist", {}).get("name")
    title = track_data.get("title")
    release_date = track_data.get("release_date")
    genres = extract_genres_from_album(album_data or {})

    return {
        "deezer_track_id": track_data.get("id"),
        "artist": artist_name,
        "title": title,
        "genre": genres,
        "tags": [],
        "year": extract_year(release_date),
        "album": track_data.get("album", {}).get("title"),
        "description": guess_description(track_data, album_data),
        "lyrics": lyrics,
        "key": None,
        "bpm": track_data.get("bpm"),
        "instruments": [],
        "audio_preview_url": track_data.get("preview"),
        "audio_preview_local_path": local_preview_path,
        "deezer_link": track_data.get("link"),
        "deezer_share": track_data.get("share"),
        "isrc": track_data.get("isrc"),
        "duration_sec": track_data.get("duration"),
        "release_date": release_date,
        "explicit_lyrics": track_data.get("explicit_lyrics"),
    }


def fetch_song_record(
    artist: str,
    title: str,
    deezer: Optional[DeezerClient] = None,
    lyrics_client: Optional[LyricsClient] = None,
) -> Dict[str, Any]:
    deezer = deezer or DeezerClient()
    lyrics_client = lyrics_client or LyricsClient()

    candidates = deezer.search_tracks(artist=artist, title=title, limit=10)
    best = deezer.choose_best_match(artist=artist, title=title, candidates=candidates)

    if not best:
        return {
            "search_artist": artist,
            "search_title": title,
            "status": "not_found_in_deezer",
        }

    track_id = best["id"]
    track_data = deezer.get_track(track_id)

    album_data = None
    album_id = track_data.get("album", {}).get("id")
    if album_id:
        try:
            album_data = deezer.get_album(album_id)
        except requests.RequestException:
            album_data = None

    canonical_artist = track_data.get("artist", {}).get("name", artist)
    canonical_title = track_data.get("title", title)

    try:
        lyrics = lyrics_client.get_lyrics(canonical_artist, canonical_title)
    except requests.RequestException:
        lyrics = None

    try:
        local_preview_path = download_preview(
            preview_url=track_data.get("preview"),
            artist=canonical_artist,
            title=canonical_title,
            track_id=track_id,
        )
    except requests.RequestException:
        local_preview_path = None

    record = build_record(
        track_data=track_data,
        lyrics=lyrics,
        album_data=album_data,
        local_preview_path=local_preview_path,
    )
    record["search_artist"] = artist
    record["search_title"] = title
    record["status"] = "ok"
    return record