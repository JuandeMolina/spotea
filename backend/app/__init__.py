from pathlib import Path

from flask import Flask

from config import Config
from app.db import SessionLocal, engine
from app.models import Base

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / 'frontend'

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path='')
app.config.from_object(Config)

Base.metadata.create_all(bind=engine)

from app.routes import main


@app.teardown_appcontext
def shutdown_session(exception=None):
    SessionLocal.remove()