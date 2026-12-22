"""Exercise the local image route without loading GPU weights."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from fastapi import FastAPI, APIRouter
from fastapi.testclient import TestClient
import creative


class CreativeTest(unittest.TestCase):
    def test_image(self):
        router = APIRouter()
        creative.routes(router, lambda: True, "test-model")
        app = FastAPI()
        app.include_router(router)
        calls = []

        def fake(url, data=None):
            calls.append(url)
            if url.endswith("/ps"):
                return {"models": [{"name": "test-model"}]}
            if url.endswith("/prompt"):
                self.assertEqual(data["prompt"]["6"]["inputs"]["text"], "test")
                return {"prompt_id": "demo"}
            if url.endswith("/history/demo"):
                return {"demo": {"outputs": {"9": {"images": [{"filename": "OpenDots_1.png"}]}}}}
            return {}

        with tempfile.TemporaryDirectory() as folder, patch.object(creative, "COMFY", Path(folder)), patch.object(creative, "request", fake):
            output = Path(folder) / "output"
            output.mkdir()
            png = Path(__file__).with_name("Dot.png").read_bytes()
            (output / "OpenDots_1.png").write_bytes(png)
            with TestClient(app) as client:
                self.assertEqual(client.post("/dot/image", json={"prompt": " "}).status_code, 400)
                response = client.post("/dot/image", json={"prompt": "test"})
                self.assertEqual(response.content, png)
                self.assertTrue(calls[1].endswith("/generate"))
                self.assertTrue(calls[-1].endswith("/free"))


if __name__ == "__main__":
    unittest.main()

