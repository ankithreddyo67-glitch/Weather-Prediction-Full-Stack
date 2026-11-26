import heapq
import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import fmean, pstdev
from urllib.parse import urlsplit

WEB = Path(__file__).resolve().parent / "web"
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
LIMITS = ((-90, 65), (0, 100), (0, 10000))


def validate_reading(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Supply temperature, humidity and rainfall.")
    for value, (low, high) in zip(values, LIMITS):
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError("A weather reading is outside its allowed range.")
    return values


def predict(observation, readings):
    previous = readings[:-1]
    scales = [pstdev(column) or 1 for column in zip(*previous)]

    def distance(index):
        return sum(((value - target) / scale) ** 2
                   for value, target, scale in zip(previous[index], observation, scales))

    nearest = heapq.nsmallest(5, range(len(previous)), key=distance)
    weights = [1 / (0.1 + math.sqrt(distance(index))) for index in nearest]
    total = sum(weights)
    return [sum(readings[index + 1][column] * weight
                for index, weight in zip(nearest, weights)) / total
            for column in range(3)]


def connect():
    import mysql.connector

    return mysql.connector.connect(
        host=os.getenv("WEATHER_DB_HOST", "127.0.0.1"),
        port=int(os.getenv("WEATHER_DB_PORT", "3306")),
        user=os.getenv("WEATHER_DB_USER", "weather_app"),
        password=os.getenv("WEATHER_DB_PASSWORD", ""),
        database=os.getenv("WEATHER_DB_NAME", "weather_prediction"),
        connection_timeout=5,
    )


def save_prediction(source, observation, prediction):
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO predictions
                   (dataset_name, temperature, humidity, rainfall,
                    predicted_temperature, predicted_humidity, predicted_rainfall)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (source, *observation, *prediction),
            )
        connection.commit()


def recent_predictions():
    with connect() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """SELECT dataset_name, predicted_temperature, predicted_humidity,
                          predicted_rainfall, created_at
                   FROM predictions ORDER BY id DESC LIMIT 10"""
            )
            results = cursor.fetchall()
    for row in results:
        row["created_at"] = row["created_at"].isoformat(sep=" ", timespec="seconds")
    return results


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
            self.send_content(200, content_type, (WEB / name).read_bytes())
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


if __name__ == "__main__":
    port = int(os.getenv("WEATHER_PORT", "8000"))
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Weather Prediction System at http://127.0.0.1:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
