import unittest
from unittest.mock import patch
from fastapi import FastAPI, Depends, status
from fastapi.testclient import TestClient

from app.api.deps import verify_api_key
from app.api.exceptions import register_exception_handlers


class TestAPIKeyDependency(unittest.TestCase):
    def setUp(self):
        self.app = FastAPI()
        register_exception_handlers(self.app)

        @self.app.get("/protected", dependencies=[Depends(verify_api_key)])
        def protected_route():
            return {"status": "ok"}

        self.client = TestClient(self.app)
        self.test_api_key = "test-secret-key-12345"

    @patch("app.core.config.configuration.API_KEY", "test-secret-key-12345")
    def test_missing_api_key_returns_401(self):
        response = self.client.get("/protected")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.json(),
            {"code": 401, "status": "error", "message": "API Key header missing", "data": None, "errors": None},
        )

    @patch("app.core.config.configuration.API_KEY", "test-secret-key-12345")
    def test_invalid_api_key_returns_403(self):
        response = self.client.get("/protected", headers={"X-API-Key": "wrong-key"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            response.json(),
            {"code": 403, "status": "error", "message": "Could not validate API Key", "data": None, "errors": None},
        )

    @patch("app.core.config.configuration.API_KEY", "test-secret-key-12345")
    def test_valid_api_key_succeeds(self):
        response = self.client.get("/protected", headers={"X-API-Key": "test-secret-key-12345"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
