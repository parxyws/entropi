import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.api.exceptions import register_exception_handlers
from app.api.routes.file import router as file_router


class TestFileRoutes(unittest.TestCase):
    def setUp(self):
        self.app = FastAPI()
        register_exception_handlers(self.app)
        self.app.include_router(file_router)

        self.client = TestClient(self.app)
        self.headers = {"X-API-Key": "test-key-123"}

    @patch("app.core.config.configuration.API_KEY", "test-key-123")
    def test_missing_api_key_returns_401(self):
        response = self.client.get("/file/template-file")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        body = response.json()
        self.assertEqual(body["code"], 401)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["message"], "API Key header missing")

    @patch("app.core.config.configuration.API_KEY", "test-key-123")
    @patch("app.api.routes.file._RESEARCH_TEMPLATE", Path("/nonexistent/file.xlsx"))
    def test_missing_file_returns_standard_404_api_response(self):
        response = self.client.get("/file/template-file", headers=self.headers)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        body = response.json()
        self.assertEqual(body["code"], 404)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["message"], "Research template file not found on server")
        self.assertIsNone(body["data"])

    @patch("app.core.config.configuration.API_KEY", "test-key-123")
    @patch("app.api.routes.file._KEYWORD_TEMPLATE", Path("/nonexistent/file-keyword.xlsx"))
    def test_missing_keyword_file_returns_standard_404_api_response(self):
        response = self.client.get("/file/template-file-keyword", headers=self.headers)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        body = response.json()
        self.assertEqual(body["code"], 404)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["message"], "Keyword template file not found on server")
        self.assertIsNone(body["data"])


if __name__ == "__main__":
    unittest.main()
