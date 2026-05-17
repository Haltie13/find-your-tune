import json

from config import DEFAULT_OUTPUT_FILE
from services.song_service import fetch_song_record
from utils.file_utils import append_jsonl


def main() -> None:
    artist = input("Artist: ").strip()
    title = input("Title: ").strip()

    record = fetch_song_record(artist, title)
    print(json.dumps(record, ensure_ascii=False, indent=2))
    append_jsonl(record, DEFAULT_OUTPUT_FILE)


if __name__ == "__main__":
    main()