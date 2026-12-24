from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("videos.db")

ALLOWED_HOSTS = {
    "youtube.com", "www.youtube.com", "youtu.be", "m.youtube.com",
    "facebook.com", "www.facebook.com", "m.facebook.com", "fb.watch",
    "instagram.com", "www.instagram.com",
    "tiktok.com", "www.tiktok.com", "vm.tiktok.com",
    "vimeo.com", "www.vimeo.com",
    "dailymotion.com", "www.dailymotion.com", "dai.ly",
    "x.com", "www.x.com", "twitter.com", "www.twitter.com"
}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                platform TEXT NOT NULL,
                title TEXT NOT NULL,
                kind TEXT NOT NULL DEFAULT 'Video',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
    if "dailymotion" in host or host == "dai.ly":
        return "Dailymotion"
    return "X / Twitter"

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/videos")
def list_videos():
    with db() as conn:
        rows = conn.execute("SELECT * FROM videos ORDER BY id DESC").fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/videos")
def add_video():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    title = (data.get("title") or "").strip()[:120] or "Saved video link"
    kind = (data.get("kind") or "Video").strip()
    if not url.startswith(("https://", "http://")):
        return jsonify(error="একটি বৈধ http/https লিংক দিন।"), 400
    platform = detect_platform(url)
    if not platform:
        return jsonify(error="এই ডেমোতে এই প্ল্যাটফর্মের লিংক সমর্থিত নয়।"), 400
    if kind not in {"Video", "Shorts", "Live", "Reel", "Other"}:
        kind = "Video"
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO videos (url, platform, title, kind) VALUES (?, ?, ?, ?)",
            (url, platform, title, kind)
        )
        video_id = cur.lastrowid
        row = conn.execute("SELECT * FROM videos WHERE id=?", (video_id,)).fetchone()
    return jsonify(dict(row)), 201

@app.delete("/api/videos/<int:video_id>")
def delete_video(video_id):
    with db() as conn:
        cur = conn.execute("DELETE FROM videos WHERE id=?", (video_id,))
    if cur.rowcount == 0:
        return jsonify(error="লিংকটি পাওয়া যায়নি।"), 404
    return jsonify(ok=True)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
