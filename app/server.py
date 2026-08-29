"""Server Flask per la dashboard health-debian."""
from pathlib import Path

from flask import Flask, jsonify, send_from_directory

import metrics

STATIC_DIR = Path(__file__).parent / "static"

app = Flask(__name__, static_folder=None)


@app.get("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.get("/<path:filename>")
def static_files(filename):
    return send_from_directory(STATIC_DIR, filename)


@app.get("/api/stats")
def api_stats():
    return jsonify(metrics.get_all_stats())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
