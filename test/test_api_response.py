import unittest
from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.api.exceptions import register_exception_handlers
from app.api.response import APIResponse, error_response, success_response



class SampleData(BaseModel):
    id: int
    name: str


class TestAPIResponse(unittest.TestCase):
    def test_success_response_helper(self):
        data = SampleData(id=1, name="Test Item")
        response = success_response(data=data, message="Fetched item successfully", code=200)

        self.assertEqual(response.code, 200)
        self.assertEqual(response.status, "success")
        self.assertEqual(response.message, "Fetched item successfully")
        self.assertEqual(response.data.id, 1)
        self.assertEqual(response.data.name, "Test Item")
        self.assertIsNone(response.errors)

    def test_error_response_helper(self):
        response = error_response(message="Invalid parameters", code=400, errors={"field": "name missing"})

        self.assertEqual(response.code, 400)
        self.assertEqual(response.status, "error")
        self.assertEqual(response.message, "Invalid parameters")
        self.assertIsNone(response.data)
        self.assertEqual(response.errors, {"field": "name missing"})

    def test_exception_handler_integration(self):
        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/trigger-http-exception")
        def trigger_http():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource missing")

        @app.get("/trigger-unhandled-exception")
        def trigger_unhandled():
            raise RuntimeError("Database connection lost")

        client = TestClient(app, raise_server_exceptions=False)

        # Test HTTP exception formatting
        res_http = client.get("/trigger-http-exception")
        self.assertEqual(res_http.status_code, 404)
        body_http = res_http.json()
        self.assertEqual(body_http["code"], 404)
        self.assertEqual(body_http["status"], "error")
        self.assertEqual(body_http["message"], "Resource missing")
        self.assertIsNone(body_http["data"])

        # Test Unhandled exception formatting
        res_unhandled = client.get("/trigger-unhandled-exception")
        self.assertEqual(res_unhandled.status_code, 500)
        body_unhandled = res_unhandled.json()
        self.assertEqual(body_unhandled["code"], 500)
        self.assertEqual(body_unhandled["status"], "error")
        self.assertEqual(body_unhandled["message"], "Internal server error")
        self.assertEqual(body_unhandled["errors"], "Database connection lost")



if __name__ == "__main__":
    unittest.main()
