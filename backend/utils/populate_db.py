import sys
from pathlib import Path
import time

sys.path.append(str(Path(__file__).resolve().parent.parent))

from clients.deezer_client import DeezerClient
from repositories.song_repository import LocalSongRepository
from services.mulan_service import mulan_service
from services.nomic_service import nomic_service
from services.qdrant_service import qdrant_service
from services.song_service import fetch_song_record


def populate() -> None:
    deezer = DeezerClient()
    repo = LocalSongRepository()

    genre_ids = [0, 132, 116, 152, 113, 165, 85, 144, 464]
    unique_tracks = {}

    for genre_id in genre_ids:
        if len(unique_tracks) >= 1000:
            break

        for index in range(0, 300, 50):
            if len(unique_tracks) >= 500:
                break

            try:
                tracks = deezer.get_chart_tracks(genre_id=genre_id, limit=50, index=index)
                if not tracks:
                    break

                for t in tracks:
                    track_id = str(t['id'])
                    if track_id not in unique_tracks:
                        unique_tracks[track_id] = t
                        if len(unique_tracks) >= 500:
                            break

                time.sleep(0.2)
            except Exception as e:
                print(f"Error fetching chart for genre {genre_id}: {e}")
                break

    print(f"Collected {len(unique_tracks)} unique track candidates from charts.")

    count = 0
    for track_id, track in unique_tracks.items():
        if count >= 500:
            break

        title = track['title']
        artist_name = track['artist']['name']
        print(f"[{count + 1}/500] Processing track {track_id}: {title} - {artist_name}...")

        try:
            if repo.exists(track_id):
                record = repo.get_by_id(track_id)
            else:
                record = fetch_song_record(
                    artist=artist_name,
                    title=title,
                    deezer=deezer,
                    repo=repo
                )

            if not record or record.get('status') != 'ok':
                print(f"Skipping track {track_id}: invalid status")
                continue

            local_preview = record.get('audio_preview_local_path')
            audio_vector = None
            text_vector = None

            desc = record.get('description') or f"Track: {record['title']}, Artist: {record['artist']}"
            lyrics = record.get('lyrics')
            if lyrics and lyrics.strip():
                desc = f"{desc} | Lyrics: {lyrics.strip()}"
            try:
                text_vector = mulan_service.embed_text(desc)
            except Exception as e:
                print(f"Embedding text failed: {e}")

            if local_preview:
                full_path = repo.data_dir / local_preview
                if full_path.exists():
                    try:
                        audio_vector = mulan_service.embed_audio(str(full_path))
                    except Exception as e:
                        print(f"Embedding audio failed: {e}")

            if audio_vector is None:
                audio_vector = text_vector
            if text_vector is None:
                text_vector = audio_vector

            nomic_vector = None
            lyrics = record.get('lyrics')
            if lyrics and lyrics.strip():
                try:
                    prefixed_lyrics = f"search_document: {lyrics.strip()}"
                    nomic_vector = nomic_service.embed_text(prefixed_lyrics)
                except Exception as e:
                    print(f"Embedding lyrics with Nolan failed: {e}")
            else:
                try:
                    prefixed_lyrics = f"search_document: {desc}"
                    nomic_vector = nomic_service.embed_text(prefixed_lyrics)
                except Exception as e:
                    print(f"Embedding fallback lyrics with Nolan failed: {e}")

            if audio_vector is None or text_vector is None or nomic_vector is None:
                print(f"Skipping track {track_id}: failed to generate embeddings")
                continue

            payload = {
                'title': record['title'],
                'artist': record['artist'],
                'album': record.get('album'),
                'preview_url': record.get('audio_preview_local_path'),
                'cover_url': record.get('cover_local_path'),
                'genre': record.get('genre', []),
                'year': record.get('year'),
                'bpm': record.get('bpm'),
                'duration_sec': record.get('duration_sec'),
            }

            qdrant_service.upsert_track(
                track_id=track_id,
                vectors={
                    'audio': audio_vector,
                    'text': text_vector,
                    'nomic_lyrics': nomic_vector
                },
                payload=payload
            )
            count += 1

            time.sleep(0.2)
        except Exception as e:
            print(f"Error processing track {track_id}: {e}")

    print(f"Successfully populated Qdrant with {count} tracks.")


if __name__ == '__main__':
    populate()
