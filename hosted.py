"""Render entry point for the P.E. Drilling estimator in app.py."""
import base64
import hmac
import io
import os
import zipfile
from http.server import ThreadingHTTPServer

import app


class CrewHandler(app.Handler):
    def parse_request(self):
        if not super().parse_request():
            return False
        provided = self.headers.get("Authorization", "").encode("utf-8")
        if hmac.compare_digest(provided, self.server.expected_auth):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="P.E. Drilling"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        self.close_connection = True
        return False


if __name__ == "__main__":
    password = os.environ.get("CREW_PASSWORD")
    if not password:
        raise SystemExit("Set CREW_PASSWORD in the hosting service's environment settings.")
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(app.BUNDLE))) as bundle:
        app.FILES = {name: bundle.read(name) for name in bundle.namelist()}
    with ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), CrewHandler) as server:
        server.expected_auth = b"Basic " + base64.b64encode(("crew:" + password).encode())
        server.serve_forever()
