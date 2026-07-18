from pathlib import Path

from flask import jsonify, request, send_from_directory
from sqlalchemy.exc import IntegrityError

from app import app
from app.db import SessionLocal
from app.models import Group, Spoteo, generate_group_code

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_DIR = PROJECT_ROOT / 'frontend'


def get_group_or_404(session, code):
    group = session.query(Group).filter_by(code=code.upper()).one_or_none()
    if group is None:
        return None
    return group


@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/api/health')
def health():
    return {
        'status': 'ok',
        'message': 'Spotea backend is running',
    }


@app.route('/api/groups', methods=['POST'])
def create_group():
    payload = request.get_json(silent=True) or {}
    name = payload.get('name', '').strip()
    if not name:
        return jsonify({'error': 'El nombre del grupo es obligatorio.'}), 400

    session = SessionLocal()
    try:
        code = generate_group_code()
        while session.query(Group).filter_by(code=code).one_or_none() is not None:
            code = generate_group_code()

        group = Group(name=name, code=code)
        session.add(group)
        session.commit()
        session.refresh(group)
        response = jsonify(group.to_dict()), 201
    except IntegrityError:
        session.rollback()
        return jsonify({'error': 'No se pudo crear el grupo. Intenta de nuevo.'}), 500
    finally:
        session.close()

    return response


@app.route('/api/groups/<code>', methods=['GET'])
def get_group(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    spoteos = [sp.to_dict() for sp in group.spoteos]
    payload = group.to_dict()
    payload['spoteos'] = spoteos
    session.close()
    return jsonify(payload)


@app.route('/api/groups/<code>/spoteos', methods=['GET'])
def list_spoteos(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    spoteos = [sp.to_dict() for sp in group.spoteos]
    session.close()
    return jsonify({'spoteos': spoteos})


@app.route('/api/groups/<code>/spoteos', methods=['POST'])
def create_spoteo(code):
    payload = request.get_json(silent=True) or {}
    name = payload.get('name', '').strip()
    description = payload.get('description', '').strip()
    if not name:
        return jsonify({'error': 'El nombre del spoteo es obligatorio.'}), 400

    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    spoteo = Spoteo(group_id=group.id, name=name, description=description)
    session.add(spoteo)
    session.commit()
    session.refresh(spoteo)
    payload = spoteo.to_dict()
    session.close()
    return jsonify(payload), 201
