import os
import json
import urllib.request
import urllib.error

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


HOST = "127.0.0.1"
PORT = 8080

AZURE_API = (
    "https://nfl-player-tracker-arber-f5e4ctayfta2fdc5."
    "westus-01.azurewebsites.net"
)

ROOT = Path(__file__).resolve().parent

API_KEY = os.environ.get("NFL_API_KEY")

if not API_KEY:
    print("ERROR: NFL_API_KEY is not set.")
    print("Run:")
    print("export NFL_API_KEY='YOUR_REAL_API_KEY'")
    raise SystemExit(1)


class Handler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def proxy_request(self):
        path = self.path

        # Example:
        # /api/players
        # becomes
        # https://...azurewebsites.net/api/players
        azure_url = AZURE_API + path

        body = None
        content_length = self.headers.get("Content-Length")

        if content_length:
            body = self.rfile.read(int(content_length))

        request = urllib.request.Request(
            azure_url,
            data=body,
            method=self.command
        )

        request.add_header("x-api-key", API_KEY)
        request.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(request) as response:
                response_body = response.read()

                self.send_response(response.status)
                self.send_header(
                    "Content-Type",
                    response.headers.get(
                        "Content-Type",
                        "application/json"
                    )
                )
                self.end_headers()
                self.wfile.write(response_body)

        except urllib.error.HTTPError as error:
            error_body = error.read()

            self.send_response(error.code)
            self.send_header(
                "Content-Type",
                "application/json"
            )
            self.end_headers()

            self.wfile.write(error_body)

        except Exception as error:
            print("Proxy error:", error)

            self.send_response(500)
            self.send_header(
                "Content-Type",
                "application/json"
            )
            self.end_headers()

            self.wfile.write(
                json.dumps({
                    "error": "Could not reach Azure API",
                    "details": str(error)
                }).encode()
            )

    def do_GET(self):
        if self.path.startswith("/api/"):
            self.proxy_request()
        else:
            super().do_GET()

    def do_POST(self):
        self.proxy_request()

    def do_PUT(self):
        self.proxy_request()

    def do_PATCH(self):
        self.proxy_request()

    def do_DELETE(self):
        self.proxy_request()


server = ThreadingHTTPServer(
    (HOST, PORT),
    Handler
)

print()
print("NFL Player Tracker Demo Server")
print("------------------------------")
print(f"Website: http://{HOST}:{PORT}")
print("Press Control + C to stop.")
print()

server.serve_forever()