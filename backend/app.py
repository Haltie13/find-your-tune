from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routers.mulan_router import router as mulan_router
from core.config import settings

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(mulan_router, prefix='/api/v1')

media_dir = Path(settings.DATA_DIR) / 'media'
media_dir.mkdir(parents=True, exist_ok=True)
app.mount('/media', StaticFiles(directory=str(media_dir)), name='media')
