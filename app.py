
from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import sqlite3
import os

app = Flask(__name__)

DB_PATH = "/tmp/vybe.db" if os.environ.get("VERCEL") else "videos.db"

ALLOWED_HOSTS = {
    "youtube.com", "www.youtube.com", "youtu.be",
    "facebook.com", "www.facebook.com", "fb.watch",
    "instagram.com", "www.instagram.com",
    "tiktok.com", "www.tiktok.com", "vm.tiktok.com",
    "vimeo.com", "www.vimeo.com",
    "dailymotion.com", "www.dailymotion.com",
    "x.com", "www.x.com", "twitter.com"
}

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                platform TEXT NOT NULL,
                title TEXT NOT NULL,
                kind TEXT NOT NULL
            )
        """)

def detect_platform(url):
    host = (urlparse(url).hostname or "").lower()

    if host not in ALLOWED_HOSTS:
        return None
    if "youtube" in host or host == "youtu.be":
        return "YouTube"
    if "facebook" in host or host == "fb.watch":
        return "Facebook"
    if "instagram" in host:
        return "Instagram"
    if "tiktok" in host:
        return "TikTok"
    if "vimeo" in host:
        return "Vimeo"
    if "dailymotion" in host:
        return "Dailymotion"
    return "X / Twitter"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/videos", methods=["GET"])
def get_videos():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT * FROM videos ORDER BY id DESC"
        ).fetchall()
    return jsonify([dict(row) for row in rows])

@app.route("/api/videos", methods=["POST"])
def add_video():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    title = (data.get("title") or "").strip()[:120]
    kind = (data.get("kind") or "Video").strip()

    if not url.startswith(("https://", "http://")):
        return jsonify(error="Invalid URL"), 400

    platform = detect_platform(url)
    if not platform:
        return jsonify(error="Unsupported platform"), 400

    if kind not in {"Video", "Shorts", "Live", "Reel", "Other"}:
        kind = "Video"

    with connect_db() as conn:
        cur = conn.execute(
            """INSERT INTO videos (url, platform, title, kind)
            VALUES (?, ?, ?, ?)""",
            (url, platform, title or "Saved video", kind)
        )

        row = conn.execute(
            "SELECT * FROM videos WHERE id = ?",
            (cur.lastrowid,)
        ).fetchone()

    return jsonify(dict(row)), 201

@app.route("/api/videos/<int:video_id>", methods=["DELETE"])
def delete_video(video_id):
    with connect_db() as conn:
        cur = conn.execute(
            "DELETE FROM videos WHERE id = ?",
            (video_id,)
        )

    if cur.rowcount == 0:
        return jsonify(error="Not found"), 404

    return jsonify(ok=True)

init_db()
