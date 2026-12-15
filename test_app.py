import os
import tempfile
import threading
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
import app


class CounterTest(unittest.TestCase):
    def test_routes(self):
        self.assertFalse(app.REMOTE)
        with tempfile.TemporaryDirectory() as tmp, app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
            old = os.getcwd()
            os.chdir(tmp)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                def get(path):
                    with urlopen(f"http://127.0.0.1:{server.server_port}{path}", timeout=3) as r:
                        return r.read()
                app.init()
                self.assertIn(b"ok", get("/health"))
                self.assertEqual(get("/"), b'{"visits": 1}')
                app.init()
                self.assertEqual(get("/"), b'{"visits": 2}')
                self.assertEqual(get("/metrics"), b"lab_visits_total 2\n")
                with self.assertRaises(HTTPError) as err:
                    get("/missing")
                err.exception.close()
                self.assertEqual(err.exception.code, 404)
            finally:
                server.shutdown()
                os.chdir(old)
