import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import app
from app.db import engine
from app.models import Base


class MembershipTestCase(unittest.TestCase):
    def setUp(self):
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        self.client = app.test_client()

    def register(self, email, password='clave-segura', display_name='Persona'):
        return self.client.post(
            '/api/auth/register',
            json={'email': email, 'password': password, 'display_name': display_name},
        )

    def login(self, email, password='clave-segura'):
        return self.client.post('/api/auth/login', json={'email': email, 'password': password})

    def test_creator_is_automatically_a_member(self):
        self.register('creadora@uni.es')

        response = self.client.post('/api/groups', json={'name': 'Equipo Roja'})
        code = response.get_json()['code']

        # Si get_group devuelve 200 (en vez de 403), la creadora ya es miembro.
        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 200)

        groups_response = self.client.get('/api/users/me/groups')
        codes = [g['code'] for g in groups_response.get_json()['groups']]
        self.assertIn(code, codes)

    def test_non_member_cannot_view_group(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Azul'})
        code = response.get_json()['code']
        self.client.post('/api/auth/logout')

        self.register('externa@uni.es')
        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 403)

    def test_join_group_with_code(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Verde'})
        code = response.get_json()['code']
        self.client.post('/api/auth/logout')

        self.register('amiga@uni.es')
        response = self.client.post(f'/api/groups/{code}/join')
        self.assertEqual(response.status_code, 201)

        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 200)

    def test_join_group_twice_conflicts(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Naranja'})
        code = response.get_json()['code']

        response = self.client.post(f'/api/groups/{code}/join')
        self.assertEqual(response.status_code, 409)

    def test_join_nonexistent_group_404(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups/NOEXISTE/join')
        self.assertEqual(response.status_code, 404)

    def test_leave_group(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Morado'})
        code = response.get_json()['code']

        response = self.client.delete(f'/api/groups/{code}/leave')
        self.assertEqual(response.status_code, 200)

        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 403)

    def test_leave_group_not_a_member_404(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Gris'})
        code = response.get_json()['code']
        self.client.post('/api/auth/logout')

        self.register('externa@uni.es')
        response = self.client.delete(f'/api/groups/{code}/leave')
        self.assertEqual(response.status_code, 404)

    def test_non_member_cannot_create_spoteo(self):
        self.register('creadora@uni.es')
        response = self.client.post('/api/groups', json={'name': 'Equipo Blanco'})
        code = response.get_json()['code']
        self.client.post('/api/auth/logout')

        self.register('externa@uni.es')
        response = self.client.post(
            f'/api/groups/{code}/spoteos',
            json={'name': 'Coches amarillos'},
        )
        self.assertEqual(response.status_code, 403)


if __name__ == '__main__':
    unittest.main()