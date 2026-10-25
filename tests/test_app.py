import os
import unittest
from app import app, recent_errors


class SmartDeployTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        recent_errors.clear()
        os.environ.pop("APP_SECRET", None)
        os.environ.pop("SIMULATE_UNHEALTHY", None)

    def tearDown(self):
        os.environ.pop("APP_SECRET", None)
        os.environ.pop("SIMULATE_UNHEALTHY", None)

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["project"], "SmartDeploy")

    def test_health_is_healthy_by_default(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "healthy")

    def test_missing_environment_failure_is_recorded(self):
        response = self.client.get("/simulate-failure?type=missing_env")
        self.assertEqual(response.status_code, 500)
        self.assertIn("APP_SECRET", response.json["error"])
        self.assertEqual(len(recent_errors), 1)

    def test_diagnose_explains_latest_error(self):
        self.client.get("/simulate-failure?type=database_timeout")
        response = self.client.get("/diagnose")
        self.assertEqual(response.status_code, 200)
        self.assertIn("database", response.json["diagnosis"]["likely_cause"].lower())

    def test_unknown_failure_type(self):
        response = self.client.get("/simulate-failure?type=unknown")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
