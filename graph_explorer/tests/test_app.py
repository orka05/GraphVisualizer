import unittest

from graph_explorer import create_app


class AppTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_home_page_renders_explorer_template(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/html")
        self.assertIn(b"Graph Explorer", response.data)
        self.assertIn(b"/static/style.css", response.data)

    def test_explorer_stylesheet_is_served(self) -> None:
        with self.client.get("/static/style.css") as response:
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.mimetype, "text/css")
            self.assertIn(b"font-family", response.data)
