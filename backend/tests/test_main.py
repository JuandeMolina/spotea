import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import app


class MainRoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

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


if __name__ == '__main__':
    unittest.main()
