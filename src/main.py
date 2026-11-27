from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / 'frontend'

app = FastAPI()


@app.get('/')
async def index():
    return FileResponse(FRONTEND_DIR / 'index.html')


app.mount('/', StaticFiles(directory=FRONTEND_DIR), name='frontend')
