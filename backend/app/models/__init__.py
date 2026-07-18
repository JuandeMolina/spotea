from datetime import datetime
import random
import string

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def generate_group_code(length=6):
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(random.choices(alphabet, k=length))


from .group import Group
from .spoteo import Spoteo

__all__ = [
    'Base',
    'Group',
    'Spoteo',
    'generate_group_code',
]





