import os
import sys
import unittest

import json

# Add parent directory to path for import
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), os.pardir))

from app import app, db
from app.models import Menu

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEST_DB = os.path.join(BASE_DIR, 'test.db')


class BasicTests(unittest.TestCase):

    def setUp(self):
        app.config['SQLALCHEMY_DATABASE_URI'] = \
            os.environ.get('TEST_DATABASE_URL') or \
            'sqlite:///' + TEST_DB
        self.app = app.test_client()
        db.drop_all()
        db.create_all()

    def tearDown(self):
        pass

    def test_home(self):
        response = self.app.get('/', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        body = json.loads(response.data)
        self.assertEqual(body['status'], 'ok')

    def test_menu_empty(self):
        response = self.app.get('/menu', follow_redirects=True)
        self.assertEqual(response.status_code, 404)

    def test_menu_item(self):
        test_name = "test"
        test_item = Menu(name=test_name)
        db.session.add(test_item)
        db.session.commit()
        response = self.app.get('/menu', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        body = json.loads(response.data)
        self.assertTrue('today_special' in body)
        self.assertEqual(body['today_special'], test_name)

    def test_health_ok(self):
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        body = json.loads(response.data)
        self.assertEqual(body['status'], 'healthy')
        self.assertEqual(body['database'], 'up')
        self.assertEqual(body['version'], '1.0.0')

    def test_health_database_down(self):
        # point the app at a database that cannot be opened
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////no/such/folder/app.db'
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 503)
        body = json.loads(response.data)
        self.assertEqual(body['status'], 'unhealthy')
        self.assertEqual(body['database'], 'down')

    def test_menu_empty_error_message(self):
        response = self.app.get('/menu')
        body = json.loads(response.data)
        self.assertEqual(body['error'], 'Sorry, the service is not available today.')

    def test_menu_returns_first_item(self):
        db.session.add(Menu(name="first"))
        db.session.add(Menu(name="second"))
        db.session.commit()
        response = self.app.get('/menu')
        body = json.loads(response.data)
        self.assertEqual(body['today_special'], 'first')

    def test_unknown_page_returns_404(self):
        response = self.app.get('/does-not-exist')
        self.assertEqual(response.status_code, 404)

    def test_post_not_allowed(self):
        response = self.app.post('/')
        self.assertEqual(response.status_code, 405)

    def test_menu_repr(self):
        self.assertEqual(repr(Menu(name="Soup")), '<Menu Soup>')


if __name__ == "__main__":
    unittest.main()
