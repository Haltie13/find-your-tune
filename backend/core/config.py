import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DEEZER_BASE: str = 'https://api.deezer.com'
    LYRICS_BASE: str = 'https://api.lyrics.ovh/v1'
    DEFAULT_TIMEOUT: int = 30
    PREVIEW_TIMEOUT: int = 60
    DEFAULT_OUTPUT_FILE: str = 'songs.jsonl'
    PREVIEWS_DIR: str = 'previews'
    DATA_DIR: str = os.getenv(
        'DATA_DIR',
        '/data' if Path('/data').exists() else str(Path(__file__).resolve().parent.parent.parent / 'data')
    )

    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent / '.env', env_file_encoding='utf-8'
    )


settings = Settings()
