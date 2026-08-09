from pathlib import Path

from flask import jsonify, request, send_from_directory
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import app
from app.db import SessionLocal
from app.models import Group, Membership, Spoteo, generate_group_code

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_DIR = PROJECT_ROOT / 'frontend'


def get_group_or_404(session, code):
    return session.query(Group).filter_by(code=code.upper()).one_or_none()


def get_membership(session, user_id, group_id):
    return session.query(Membership).filter_by(user_id=user_id, group_id=group_id).one_or_none()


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
@login_required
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
        session.flush()  # para tener group.id antes del commit

        membership = Membership(user_id=current_user.id, group_id=group.id)
        session.add(membership)

        session.commit()
        session.refresh(group)
        response = jsonify(group.to_dict()), 201
    except IntegrityError:
        session.rollback()
        return jsonify({'error': 'No se pudo crear el grupo. Intenta de nuevo.'}), 500
    finally:
        session.close()

    return response


@app.route('/api/groups/<code>/join', methods=['POST'])
@login_required
def join_group(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    if get_membership(session, current_user.id, group.id) is not None:
        session.close()
        return jsonify({'error': 'Ya eres miembro de este grupo.'}), 409

    membership = Membership(user_id=current_user.id, group_id=group.id)
    session.add(membership)
    session.commit()
    session.refresh(membership)
    payload = membership.to_dict()
    session.close()
    return jsonify(payload), 201


@app.route('/api/groups/<code>/leave', methods=['DELETE'])
@login_required
def leave_group(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    membership = get_membership(session, current_user.id, group.id)
    if membership is None:
        session.close()
        return jsonify({'error': 'No eres miembro de este grupo.'}), 404

    session.delete(membership)
    session.commit()
    session.close()
    return jsonify({'status': 'ok'})


@app.route('/api/users/me/groups', methods=['GET'])
@login_required
def my_groups():
    session = SessionLocal()
    memberships = session.query(Membership).filter_by(user_id=current_user.id).all()
    groups = [m.group.to_dict() for m in memberships]
    session.close()
    return jsonify({'groups': groups})


@app.route('/api/groups/<code>', methods=['GET'])
@login_required
def get_group(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    if get_membership(session, current_user.id, group.id) is None:
        session.close()
        return jsonify({'error': 'No eres miembro de este grupo.'}), 403

    spoteos = [sp.to_dict() for sp in group.spoteos]
    payload = group.to_dict()
    payload['spoteos'] = spoteos
    session.close()
    return jsonify(payload)


@app.route('/api/groups/<code>/spoteos', methods=['GET'])
@login_required
def list_spoteos(code):
    session = SessionLocal()
    group = get_group_or_404(session, code)
    if group is None:
        session.close()
        return jsonify({'error': 'Grupo no encontrado.'}), 404

    if get_membership(session, current_user.id, group.id) is None:
        session.close()
        return jsonify({'error': 'No eres miembro de este grupo.'}), 403

    spoteos = [sp.to_dict() for sp in group.spoteos]
    session.close()
    return jsonify({'spoteos': spoteos})


@app.route('/api/groups/<code>/spoteos', methods=['POST'])
@login_required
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

    if get_membership(session, current_user.id, group.id) is None:
        session.close()
        return jsonify({'error': 'No eres miembro de este grupo.'}), 403

    spoteo = Spoteo(group_id=group.id, name=name, description=description)
    session.add(spoteo)
    session.commit()
    session.refresh(spoteo)
    payload = spoteo.to_dict()
    session.close()
    return jsonify(payload), 201