import re

from flask import jsonify, request
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError

from app import app
from app.db import SessionLocal
from app.models import User

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


@app.route('/api/auth/register', methods=['POST'])
def register():
    payload = request.get_json(silent=True) or {}
    email = payload.get('email', '').strip().lower()
    password = payload.get('password', '')
    display_name = payload.get('display_name', '').strip()

    if not email or not EMAIL_RE.match(email):
        return jsonify({'error': 'Introduce un email válido.'}), 400
    if len(password) < 8:
        return jsonify({'error': 'La contraseña debe tener al menos 8 caracteres.'}), 400
    if not display_name:
        return jsonify({'error': 'El nombre para mostrar es obligatorio.'}), 400

    session = SessionLocal()
    try:
        user = User(email=email, display_name=display_name)
        user.set_password(password)
        session.add(user)
        session.commit()
        session.refresh(user)
        login_user(user)
        response = jsonify(user.to_dict()), 201
    except IntegrityError:
        session.rollback()
        return jsonify({'error': 'Ese email ya está registrado.'}), 409
    finally:
        session.close()

    return response


@app.route('/api/auth/login', methods=['POST'])
def login():
    payload = request.get_json(silent=True) or {}
    email = payload.get('email', '').strip().lower()
    password = payload.get('password', '')

    session = SessionLocal()
    user = session.query(User).filter_by(email=email).one_or_none()
    session.close()

    if user is None or not user.check_password(password):
        return jsonify({'error': 'Email o contraseña incorrectos.'}), 401

    login_user(user)
    return jsonify(user.to_dict())


@app.route('/api/auth/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'status': 'ok'})


@app.route('/api/auth/me', methods=['GET'])
@login_required
def me():
    return jsonify(current_user.to_dict())