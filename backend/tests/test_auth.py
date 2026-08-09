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


class AuthRoutesTestCase(unittest.TestCase):
    def setUp(self):
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        self.client = app.test_client()

    def register(self, email='ana@uni.es', password='clave-segura', display_name='Ana'):
        return self.client.post(
            '/api/auth/register',
            json={'email': email, 'password': password, 'display_name': display_name},
        )

    def test_register_creates_user_and_logs_in(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)

        data = response.get_json()
        self.assertEqual(data['email'], 'ana@uni.es')
        self.assertNotIn('password', data)
        self.assertNotIn('password_hash', data)

        # La sesión ya debería estar iniciada tras el registro.
        me_response = self.client.get('/api/auth/me')
        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.get_json()['email'], 'ana@uni.es')

    def test_register_rejects_duplicate_email(self):
        self.register()
        response = self.register()
        self.assertEqual(response.status_code, 409)

    def test_register_rejects_invalid_email(self):
        response = self.register(email='no-es-un-email')
        self.assertEqual(response.status_code, 400)

    def test_register_rejects_short_password(self):
        response = self.register(password='corta')
        self.assertEqual(response.status_code, 400)

    def test_login_with_correct_credentials(self):
        self.register(email='bea@uni.es', password='clave-segura')
        self.client.post('/api/auth/logout')

        response = self.client.post(
            '/api/auth/login',
            json={'email': 'bea@uni.es', 'password': 'clave-segura'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['email'], 'bea@uni.es')

    def test_login_with_wrong_password_fails(self):
        self.register(email='cris@uni.es', password='clave-segura')
        self.client.post('/api/auth/logout')

        response = self.client.post(
            '/api/auth/login',
            json={'email': 'cris@uni.es', 'password': 'incorrecta'},
        )
        self.assertEqual(response.status_code, 401)

    def test_me_requires_login(self):
        response = self.client.get('/api/auth/me')
        self.assertEqual(response.status_code, 401)

    def test_logout_clears_session(self):
        self.register(email='dan@uni.es')
        self.client.post('/api/auth/logout')

        response = self.client.get('/api/auth/me')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()