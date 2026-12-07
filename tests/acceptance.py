import json
import os
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class MenuAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.base_url = os.environ["APP_BASE_URL"].rstrip("/")

    def test_visitor_can_check_service_and_read_todays_special(self):
        with urlopen(f"{self.base_url}/", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "application/json")
            self.assertEqual(json.load(response), {"status": "ok"})

        with urlopen(f"{self.base_url}/menu", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "application/json")
            self.assertEqual(json.load(response), {"today_special": "Baked potatoes"})

    def test_visitor_cannot_change_the_menu_with_post(self):
        request = Request(
            f"{self.base_url}/menu",
            data=b'{"today_special": "Vegetable soup"}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as rejected:
            urlopen(request, timeout=5)
        with rejected.exception as response:
            self.assertEqual(response.code, 405)
            self.assertIn("GET", response.headers["Allow"].split(", "))
