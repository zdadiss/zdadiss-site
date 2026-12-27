import glob
import json
import os
import re
from flask import Flask, render_template

app = Flask(__name__)

def load_yt_json():
    static_dir = os.path.join(app.root_path, "static")
    json_files = sorted(glob.glob(os.path.join(static_dir, "*.json")))
    if not json_files:
        return [{"title": "no .json found in static/", "video_id": ""}]
    with open(json_files[0], "r", encoding="utf-8") as f:
        raw = json.load(f)

    # Support Frutiger Aero Archive's nested {"ols": [{"li": [{"a": {...}}]}]} format
    if isinstance(raw, dict) and "ols" in raw:
        items = []
        for group in raw.get("ols", []):
            if isinstance(group, dict):
                items.extend(group.get("li", []))
    else:
        items = raw if isinstance(raw, list) else raw.get("tracks") or raw.get("songs") or raw.get("playlist") or []

    tracks = []
    for item in items:
        if not isinstance(item, dict):
            continue
        # Unwrap the inner "a" object if present
        info = item.get("a") if isinstance(item.get("a"), dict) else item

        title = info.get("title") or info.get("name") or info.get("song") or "Untitled"
        title = re.sub(r"\s+", " ", title).strip()
        artist = info.get("artist") or info.get("author") or ""
        if artist and artist.lower() not in title.lower():
            title = f"{title} — {artist}"

        vid = info.get("@data-video-id") or info.get("videoId") or info.get("video_id") or info.get("id") or ""
        if not vid and info.get("url"):
            m = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", info["url"])
            vid = m.group(1) if m else ""
        if vid:
            tracks.append({"title": title, "video_id": vid})

    return tracks or [{"title": "no video IDs found in JSON", "video_id": ""}]


SITE_DATA = {
    "title": "ズダディス // zdadiss",
    "header": "=ズダディス // zdadiss",
    "gif_url": "/static/l-lawliet.gif",
    "socials": [
        {"name": "youtube", "url": "https://youtube.com/@zdadiss", "icon": "yt"},
        {"name": "steam", "url": "https://steamcommunity.com/profiles/76561199831957121/", "icon": "steam"},
    ],
    "about_text": (
        "welcome to my corner of the internet. i'm zdadiss (ズダディス), "
        "a moroccan future creator and full-time arch linux user. i spend most "
        "of my time learning japanese, tweaking linux configs, playing games, "
        "and hunting down good fragrances and anime."
    ),
    "interests": {
        "games": "geometry dash, osu!, chess, indie games",
        "rotation": "fragrances, vocaloid / music, anime, arch linux, japanese",
        "profiles": [
            {"name": "fragrantica", "url": "https://www.fragrantica.com/@zdadiss"},
            {"name": "psn", "url": "https://psnprofiles.com/zdadiss"},
            {"name": "chess", "url": "https://www.chess.com/member/zdadiss"},
            {"name": "github", "url": "https://github.com/zdadiss"},
        ],
    },
}

@app.route("/")
def home():
    data = dict(SITE_DATA)
    data["playlist"] = load_yt_json()
    return render_template("index.html", data=data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=5050)
