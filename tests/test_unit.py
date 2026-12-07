import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app import app


class MenuRouteUnitTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("app.routes.Menu")
    def test_menu_returns_name_from_query(self, menu_model):
        menu_model.query.first.return_value = SimpleNamespace(name="Vegetable soup")

        response = self.client.get("/menu")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"today_special": "Vegetable soup"})
        menu_model.query.first.assert_called_once_with()

    @patch("app.routes.Menu")
    def test_menu_returns_error_when_query_is_empty(self, menu_model):
        menu_model.query.first.return_value = None

        response = self.client.get("/menu")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.get_json(),
            {"error": "Sorry, the service is not available today."},
        )
