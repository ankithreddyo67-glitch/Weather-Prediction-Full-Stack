import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from database import recent_predictions, save_prediction
from model import predict
from validation import validate_reading

WEB = Path(__file__).resolve().parent / "web"
STATIC = {
    "/evaluation.js": ("evaluation.js", "text/javascript; charset=utf-8"),
    "/csv.js": ("csv.js", "text/javascript; charset=utf-8"),
    "/api.js": ("api.js", "text/javascript; charset=utf-8"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        self.send_content(status, "application/json; charset=utf-8",
                          json.dumps(payload).encode("utf-8"))

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/history":
            try:
                records = recent_predictions()
            except Exception as error:
                self.log_error("History unavailable (%s)", type(error).__name__)
                self.send_json(503, {"error": "Cannot load history. Check MySQL configuration."})
                return
            self.send_json(200, {"records": records})
        elif path in STATIC:
            name, content_type = STATIC[path]
            asset = WEB / name
            if not asset.is_file():
                self.send_json(404, {"error": "Copy the web folder from the full project beside server.py to open the dashboard."})
                return
            self.send_content(200, content_type, asset.read_bytes())
        else:
            self.send_json(404, {"error": "Page not found."})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/predict":
            self.send_json(404, {"error": "Endpoint not found."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Send application/json."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 3_000_000:
                self.send_json(413, {"error": "Request must be between 1 byte and 3 MB."})
                return
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise ValueError("Supply a JSON object.")
            observation = validate_reading(request.get("observation"))
            readings = request.get("readings")
            if not isinstance(readings, list) or not 31 <= len(readings) <= 20000:
                raise ValueError("Supply 31 to 20,000 daily readings.")
            for reading in readings:
                validate_reading(reading)
            source = request.get("source")
            if not isinstance(source, str) or not source.strip() or len(source) > 255:
                raise ValueError("Supply a dataset name of 1 to 255 characters.")
            save = request.get("save", True)
            if not isinstance(save, bool):
                raise ValueError("Save must be true or false.")
        except (UnicodeError, RecursionError):
            self.send_json(400, {"error": "Malformed request."})
            return
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        result = predict(observation, readings)
        if save:
            try:
                save_prediction(source, observation, result)
            except Exception as error:
                self.log_error("Prediction could not be saved (%s)", type(error).__name__)
                self.send_json(200, {"prediction": result, "saved": False,
                                    "warning": "Prediction calculated. MySQL could not save it."})
                return
        self.send_json(200, {"prediction": result, "saved": save})


def main():
    try:
        port = int(os.getenv("WEATHER_PORT", "8000"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("WEATHER_PORT must be a number from 1 to 65535.", flush=True)
        return 1

    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as error:
        print(f"Could not start the server on 127.0.0.1:{port}: {error}", flush=True)
        print("If the port is in use, set WEATHER_PORT to an unused port and retry.", flush=True)
        return 1

    with server:
        print(f"Open http://127.0.0.1:{port}/ in Chrome or Edge.", flush=True)
        print("Keep this window open. Press Ctrl+C to stop the server.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

