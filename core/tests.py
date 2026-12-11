from django.test import SimpleTestCase




class HandlerTest(SimpleTestCase):
    def test_health_get_returns_200(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)

    def test_get_method_content_type(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.headers["Content-Type"], "application/json")

    def test_health_post_returns_405(self):
        response = self.client.post("/api/health/")
        self.assertEqual(response.status_code, 405)

    def test_get_body(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.json(), {"status": "ok"})