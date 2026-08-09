import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / '.env')


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-change-me')