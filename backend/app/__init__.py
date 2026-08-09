from pathlib import Path

from flask import Flask
from flask_login import LoginManager

from config import Config
from app.db import SessionLocal, engine
from app.models import Base, User

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / 'frontend'

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path='')
app.config.from_object(Config)

Base.metadata.create_all(bind=engine)

login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return SessionLocal().get(User, int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    from flask import jsonify
    return jsonify({'error': 'Debes iniciar sesión.'}), 401


from app.routes import main
from app.routes import auth


@app.teardown_appcontext
def shutdown_session(exception=None):
    SessionLocal.remove()