import io
import os
import socket
import sys
import threading
import time
import uuid
from pathlib import Path

import qrcode
import webview
import yt_dlp
from flask import Flask, jsonify, render_template, request, send_file, send_from_directory

def get_base_dir() -> Path:
    """Return the directory for bundled resources (PyInstaller or script dir)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def get_app_dir() -> Path:
    """Return the directory where the executable or script resides."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
APP_DIR = get_app_dir()
SONGS_DIR = APP_DIR / "songs"
SONGS_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_EXTENSIONS = {".mp4", ".webm", ".mkv", ".mov", ".mp3", ".wav", ".m4a"}

HIT_SONGS = [
    # สตริง (String / Pop-Rock)
    {"id": "hit:s1", "title": "ซ่อน(ไม่)หา (Ghost)", "artist": "Jeff Satur", "category": "สตริง", "type": "youtube", "src": "3f9G0vX7H7g"},
    {"id": "hit:s2", "title": "นะหน้าทอง", "artist": "โจอี้ ภูวศิษฐ์", "category": "สตริง", "type": "youtube", "src": "2t5dY6v0G7c"},
    {"id": "hit:s3", "title": "เลือดกรุ๊ปบี (B Blood Type)", "artist": "CHRRISSA", "category": "สตริง", "type": "youtube", "src": "7jL4f1K3Z2Q"},
    {"id": "hit:s4", "title": "โต๊ะริม (melt)", "artist": "NONT TANONT", "category": "สตริง", "type": "youtube", "src": "8hB3X1W7M2A"},
    {"id": "hit:s5", "title": "วาดไว้ (recall)", "artist": "BOWKYLION", "category": "สตริง", "type": "youtube", "src": "5K2X9L4J1P8"},
    {"id": "hit:s6", "title": "ถ้าเราเจอกันอีก (Until Then)", "artist": "Tilly Birds", "category": "สตริง", "type": "youtube", "src": "9M4N2P6Q8R1"},
    {"id": "hit:s7", "title": "พิง", "artist": "NONT TANONT", "category": "สตริง", "type": "youtube", "src": "1A2B3C4D5E6"},
    {"id": "hit:s8", "title": "แฟนใหม่หน้าคุ้น", "artist": "MAIYARAP x MILLI", "category": "สตริง", "type": "youtube", "src": "4Z7X8C9V1B2"},
    # ลูกทุ่ง (Luk Thung)
    {"id": "hit:l1", "title": "คาถาขุนแผน (หลวงพ่อกวย)", "artist": "กานต์ ทศน", "category": "ลูกทุ่ง", "type": "youtube", "src": "6K8L9M0N1P2"},
    {"id": "hit:l2", "title": "รักควรมีสองคน", "artist": "พร จันทพร x เนย ภัสวรรณ", "category": "ลูกทุ่ง", "type": "youtube", "src": "7Q8W9E0R1T2"},
    {"id": "hit:l3", "title": "สิมาฮักหยังตอนนี้", "artist": "ต่าย อรทัย", "category": "ลูกทุ่ง", "type": "youtube", "src": "8Y9U0I1O2P3"},
    {"id": "hit:l4", "title": "บักแตงโม", "artist": "วงฮันแนว", "category": "ลูกทุ่ง", "type": "youtube", "src": "9A0S1D2F3G4"},
    {"id": "hit:l5", "title": "มนต์รักตจว.", "artist": "ไผ่ พงศธร", "category": "ลูกทุ่ง", "type": "youtube", "src": "2H3J4K5L6Z7"},
    {"id": "hit:l6", "title": "เต่างอย", "artist": "จินตหรา พูนลาภ", "category": "ลูกทุ่ง", "type": "youtube", "src": "3X4C5V6B7N8"},
    {"id": "hit:l7", "title": "ผู้สาวขาเลาะ", "artist": "ลำไย ไหทองคำ", "category": "ลูกทุ่ง", "type": "youtube", "src": "4M5N6B7V8C9"},
    {"id": "hit:l8", "title": "คำแพง", "artist": "แซ็ค ชุมแพ", "category": "ลูกทุ่ง", "type": "youtube", "src": "5Q6W7E8R9T0"},
]

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)


def get_local_ip() -> str:
    """Detect the local LAN IP address for mobile/tablet QR code connection."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def find_free_port(start_port: int = 5000) -> int:
    for port in range(start_port, start_port + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 5000


SERVER_PORT = find_free_port(5000)
LOCAL_IP = get_local_ip()

# Thread-safe playback & queue state
state_lock = threading.Lock()
state = {
    "current": None,       # {"id": ..., "title": ..., "type": "local"|"youtube"|"url", "src": ...}
    "queue": [],           # list of song dicts
    "is_playing": False,
    "vocal_cut": False,
    "command_seq": 0,      # incremented when desktop player should react (play/pause/next/jump)
    "last_command": None,  # "play" | "pause" | "toggle" | "load" | "vocal_cut"
}


def scan_local_songs():
    """Scan SONGS_DIR for supported media files."""
    songs = []
    if not SONGS_DIR.exists():
        return songs
    for p in sorted(SONGS_DIR.rglob("*")):
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
            rel = p.relative_to(SONGS_DIR).as_posix()
            songs.append({
                "id": f"local:{rel}",
                "title": p.stem,
                "artist": p.parent.name if p.parent != SONGS_DIR else "Local",
                "type": "local",
                "src": f"/media/{rel}",
            })
    return songs


def extract_youtube_id(url: str) -> str | None:
    url = url.strip()
    if "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0].split("&")[0]
    if "youtube.com/watch" in url and "v=" in url:
        return url.split("v=")[1].split("&")[0]
    if "youtube.com/embed/" in url:
        return url.split("youtube.com/embed/")[1].split("?")[0].split("&")[0]
    return None


@app.route("/")
def player_page():
    remote_url = f"http://{LOCAL_IP}:{SERVER_PORT}/remote"
    return render_template(
        "player.html",
        remote_url=remote_url,
        songs_dir=str(SONGS_DIR),
    )


@app.route("/remote")
def remote_page():
    return render_template("remote.html")


@app.route("/qr.png")
def qr_image():
    remote_url = f"http://{LOCAL_IP}:{SERVER_PORT}/remote"
    img = qrcode.make(remote_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


@app.route("/media/<path:filename>")
def serve_media(filename):
    return send_from_directory(SONGS_DIR, filename)


@app.route("/api/songs", methods=["GET"])
def api_songs():
    q = request.args.get("q", "").strip().lower()
    songs = scan_local_songs()
    if q:
        songs = [
            s for s in songs
            if q in s["title"].lower() or q in s["artist"].lower()
        ]
    return jsonify({"songs": songs, "songs_dir": str(SONGS_DIR)})


@app.route("/api/hits", methods=["GET"])
def api_hits():
    q = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip()
    hits = HIT_SONGS
    if category:
        hits = [s for s in hits if s["category"] == category]
    if q:
        hits = [
            s for s in hits
            if q in s["title"].lower() or q in s["artist"].lower() or q in s["category"].lower()
        ]
    return jsonify({"hits": hits})


@app.route("/api/youtube/search", methods=["GET"])
def api_youtube_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"results": []})
    search_query = f"ytsearch8:{q} คาราโอเกะ"
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "skip_download": True,
    }
    results = []
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(search_query, download=False)
            for entry in info.get("entries", []) or []:
                vid = entry.get("id")
                if not vid:
                    continue
                results.append({
                    "id": f"yt:{vid}",
                    "title": entry.get("title") or "YouTube Video",
                    "artist": entry.get("uploader") or entry.get("channel") or "YouTube",
                    "type": "youtube",
                    "src": vid,
                })
    except Exception as e:
        return jsonify({"results": [], "error": str(e)}), 500
    return jsonify({"results": results})


@app.route("/api/youtube/stream", methods=["GET"])
def api_youtube_stream():
    src = request.args.get("src", "").strip()
    title = request.args.get("title", "").strip()
    if not src and not title:
        return jsonify({"error": "Missing src"}), 400

    query = f"ytsearch1:{title} คาราโอเกะ" if title else f"https://www.youtube.com/watch?v={src}"

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "skip_download": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=False)
            entries = info.get("entries") or []
            if entries and entries[0].get("id"):
                return jsonify({"video_id": entries[0]["id"]})
            if info.get("id"):
                return jsonify({"video_id": info["id"]})
        return jsonify({"error": "No video found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/state", methods=["GET"])
def api_state():
    with state_lock:
        return jsonify({
            "current": state["current"],
            "queue": list(state["queue"]),
            "is_playing": state["is_playing"],
            "vocal_cut": state["vocal_cut"],
            "command_seq": state["command_seq"],
            "last_command": state["last_command"],
        })


@app.route("/api/queue/add", methods=["POST"])
def api_queue_add():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    song_type = data.get("type", "local")
    src = (data.get("src") or "").strip()

    if not src:
        return jsonify({"error": "Missing song source"}), 400

    if song_type == "url":
        yt_id = extract_youtube_id(src)
        if yt_id:
            song_type = "youtube"
            src = yt_id
            if not title:
                title = f"YouTube ({yt_id})"
        elif not title:
            title = src.split("/")[-1] or "Video URL"

    item = {
        "uid": str(uuid.uuid4())[:8],
        "title": title or "Untitled Song",
        "artist": data.get("artist", ""),
        "type": song_type,
        "src": src,
    }

    with state_lock:
        if state["current"] is None:
            state["current"] = item
            state["is_playing"] = True
            state["command_seq"] += 1
            state["last_command"] = "load"
        else:
            state["queue"].append(item)

    return jsonify({"ok": True, "item": item})


@app.route("/api/queue/play_item", methods=["POST"])
def api_queue_play_item():
    data = request.get_json(silent=True) or {}
    uid = data.get("uid")
    with state_lock:
        idx = next((i for i, item in enumerate(state["queue"]) if item["uid"] == uid), None)
        if idx is None:
            return jsonify({"error": "Song not found in queue"}), 404
        chosen = state["queue"].pop(idx)
        state["current"] = chosen
        state["is_playing"] = True
        state["command_seq"] += 1
        state["last_command"] = "load"
    return jsonify({"ok": True, "current": chosen})


@app.route("/api/queue/remove", methods=["POST"])
def api_queue_remove():
    data = request.get_json(silent=True) or {}
    uid = data.get("uid")
    with state_lock:
        state["queue"] = [item for item in state["queue"] if item["uid"] != uid]
    return jsonify({"ok": True})


@app.route("/api/queue/move_up", methods=["POST"])
def api_queue_move_up():
    data = request.get_json(silent=True) or {}
    uid = data.get("uid")
    with state_lock:
        idx = next((i for i, item in enumerate(state["queue"]) if item["uid"] == uid), None)
        if idx is not None and idx > 0:
            state["queue"][idx - 1], state["queue"][idx] = state["queue"][idx], state["queue"][idx - 1]
    return jsonify({"ok": True})


@app.route("/api/control", methods=["POST"])
def api_control():
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    with state_lock:
        if action == "next":
            if state["queue"]:
                state["current"] = state["queue"].pop(0)
                state["is_playing"] = True
                state["command_seq"] += 1
                state["last_command"] = "load"
            else:
                state["current"] = None
                state["is_playing"] = False
                state["command_seq"] += 1
                state["last_command"] = "load"
        elif action == "toggle":
            state["is_playing"] = not state["is_playing"]
            state["command_seq"] += 1
            state["last_command"] = "play" if state["is_playing"] else "pause"
        elif action == "play":
            state["is_playing"] = True
            state["command_seq"] += 1
            state["last_command"] = "play"
        elif action == "pause":
            state["is_playing"] = False
            state["command_seq"] += 1
            state["last_command"] = "pause"
        elif action == "vocal_cut":
            state["vocal_cut"] = not state["vocal_cut"]
            state["command_seq"] += 1
            state["last_command"] = "vocal_cut"
        else:
            return jsonify({"error": "Unknown action"}), 400
    return jsonify({"ok": True})


def start_server():
    app.run(host="0.0.0.0", port=SERVER_PORT, debug=False, use_reloader=False, threaded=True)


if __name__ == "__main__":
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    time.sleep(0.6)

    webview.create_window(
        "Karaoke Nongalex",
        f"http://127.0.0.1:{SERVER_PORT}/",
        width=1280,
        height=760,
        min_size=(960, 600),
    )
    webview.start()
