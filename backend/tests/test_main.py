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


class MainRoutesTestCase(unittest.TestCase):
    def setUp(self):
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        self.client = app.test_client()
        # La mayoría de rutas ahora requieren sesión iniciada.
        self.client.post(
            '/api/auth/register',
            json={'email': 'user@uni.es', 'password': 'clave-segura', 'display_name': 'Usuario'},
        )

    def test_health_route_returns_status(self):
        response = self.client.get('/api/health')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'status': 'ok', 'message': 'Spotea backend is running'})

    def test_create_and_retrieve_group(self):
        response = self.client.post('/api/groups', json={'name': 'Equipo Roja'})
        self.assertEqual(response.status_code, 201)

        data = response.get_json()
        self.assertIn('code', data)
        self.assertEqual(data['name'], 'Equipo Roja')

        code = data['code']
        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        self.assertEqual(data['name'], 'Equipo Roja')
        self.assertEqual(data['code'], code)
        self.assertEqual(data['spoteos'], [])

    def test_create_spoteo_in_group(self):
        response = self.client.post('/api/groups', json={'name': 'Equipo Azul'})
        self.assertEqual(response.status_code, 201)
        code = response.get_json()['code']

        response = self.client.post(
            f'/api/groups/{code}/spoteos',
            json={'name': 'Coches amarillos', 'description': 'Buscar coches de ese color'},
        )
        self.assertEqual(response.status_code, 201)

        data = response.get_json()
        self.assertEqual(data['name'], 'Coches amarillos')
        self.assertEqual(data['description'], 'Buscar coches de ese color')

        response = self.client.get(f'/api/groups/{code}')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(len(data['spoteos']), 1)
        self.assertEqual(data['spoteos'][0]['name'], 'Coches amarillos')

    def test_group_routes_require_login(self):
        self.client.post('/api/auth/logout')

        response = self.client.post('/api/groups', json={'name': 'Sin sesión'})
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()