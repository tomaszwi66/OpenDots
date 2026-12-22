"""Integration smoke test using an isolated data directory."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
import opendots


class SmokeTest(unittest.TestCase):
    def test_routes(self):
        def probe(app, **kwargs):
            with TestClient(app) as client:
                self.assertIn('/dot.js', client.get('/').text)
                for path in ('dot.js', 'Dot.png', 'lab.html', 'lab.js', 'worker.js', 'pyodide/pyodide.js'):
                    self.assertEqual(client.get('/' + path).status_code, 200, path)
                self.assertIn(client.post('/dot/gpu').status_code, (401, 403))

        original = Path.cwd()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            data = Path(folder)
            with patch.object(opendots, 'DATA', data), patch.object(opendots, 'CONFIG', data / 'settings.json'), patch('uvicorn.run', probe):
                try:
                    opendots.serve()
                finally:
                    os.chdir(original)


if __name__ == '__main__':
    unittest.main()

