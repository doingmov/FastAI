from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / 'frontend'

api = FastAPI()


@api.get('/users/me')
async def get_me():
    return {
        'email': 'example@example.com',
        'isActive': True,
        'profileId': '1',
        'registeredAt': '2025-06-15T18:29:56+00:00',
        'updatedAt': '2025-06-15T18:29:56+00:00',
        'username': 'user123',
    }


app = FastAPI()
app.mount('/frontend-api', api)


@app.get('/')
async def index():
    return FileResponse(FRONTEND_DIR / 'index.html')


app.mount('/', StaticFiles(directory=FRONTEND_DIR), name='frontend')
