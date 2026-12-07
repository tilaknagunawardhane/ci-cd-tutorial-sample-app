import os
import sys
import unittest

import json

# Add parent directory to path for import
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), os.pardir))

from app import app, db
from app.models import Menu
from seed import Seeder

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

    def test_seed_can_run_twice_without_duplicating_menu_items(self):
        with app.app_context():
            seeder = Seeder()
            seeder.populate_database()
            seeder.populate_database()

            self.assertEqual(Menu.query.count(), 1)
            self.assertEqual(Menu.query.one().name, "Baked potatoes")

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

    def test_health_reports_commit(self):
        os.environ['RENDER_GIT_COMMIT'] = 'abc123'
        self.addCleanup(os.environ.pop, 'RENDER_GIT_COMMIT')
        response = self.app.get('/health')
        body = json.loads(response.data)
        self.assertEqual(body['commit'], 'abc123')

if __name__ == "__main__":
    unittest.main()
