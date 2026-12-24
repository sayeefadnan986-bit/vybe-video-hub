# VYBE — Video Link Hub

A responsive Flask app for saving and organizing video links from supported platforms.

## Features
- Save links from YouTube, Facebook, Instagram, TikTok, Vimeo, Dailymotion and X.
- Label links as Video, Shorts, Live, Reel or Other.
- Search and filter your saved links.
- Delete saved links.
- Responsive dark premium interface.
- SQLite database created automatically.

## Important limitation
This project is a **video-link organizer**, not a tool for extracting or downloading videos from social platforms. It opens the original platform link. Downloading from YouTube, Facebook, Instagram, TikTok or other services may be restricted by their terms or copyright law. Only download content when you own it or have explicit permission, using the platform's authorized download/export options.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:

   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000`.

## Publish the source on GitHub
1. Create a new repository on GitHub, for example `vybe-video-hub`.
2. Upload these project files (do not upload `videos.db`).
3. For public hosting, deploy the Flask app to a Python host such as Render. GitHub Pages alone cannot run Flask/Python.
4. Set the start command to `gunicorn app:app` and add `gunicorn` to `requirements.txt` if deploying with Gunicorn.

## Before public deployment
This starter project is intended for local learning. Add authentication, CSRF protection, rate limiting, HTTPS, production server settings, and persistent database storage before exposing it publicly. Do not run Flask's debug server in production.
