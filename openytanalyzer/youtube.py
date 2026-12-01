"""YouTube metadata extraction (yt-dlp), thumbnail downloading, and image encoding."""

from __future__ import annotations

import base64
import io
import json
import re
import shutil
import statistics
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import USER_AGENT

try:
    from PIL import Image

    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

DEFAULT_IMAGE_WIDTH = 640
THUMBNAIL_QUALITIES = (
    "maxresdefault.jpg",
    "sddefault.jpg",
    "hqdefault.jpg",
    "mqdefault.jpg",
)


@dataclass
class VideoRecord:
    video_id: str
    channel_name: str
    channel_slug: str
    title: str
    view_count: int
    duration: int | None
    outlier_score: float
    group: str
    thumb_rel_path: str
    fallback_urls: list[str]


class CancelToken:
    """Thread-safe cancellation token that actively interrupts running subprocesses and HTTP connections."""

    def __init__(self) -> None:
        self.event = threading.Event()
        self._lock = threading.Lock()
        self._active_proc: subprocess.Popen[str] | None = None
        self._active_conn: Any = None

    def reset(self) -> None:
        with self._lock:
            self.event.clear()
            self._active_proc = None
            self._active_conn = None

    def is_set(self) -> bool:
        return self.event.is_set()

    def wait(self, seconds: float) -> bool:
        return self.event.wait(seconds)

    def register_proc(self, proc: subprocess.Popen[str] | None) -> None:
        with self._lock:
            self._active_proc = proc

    def register_conn(self, conn: Any) -> None:
        with self._lock:
            self._active_conn = conn

    def cancel(self) -> None:
        self.event.set()
        with self._lock:
            proc = self._active_proc
            conn = self._active_conn
        if proc is not None:
            try:
                proc.terminate()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def slugify(text: str, max_length: int = 50) -> str:
    cleaned = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    cleaned = re.sub(r"[-\s]+", "_", cleaned)
    return (cleaned[:max_length].strip("_")) or "channel"


def normalize_channel_url(url: str) -> str:
    cleaned = url.strip().rstrip("/")
    if not cleaned.startswith(("http://", "https://")):
        cleaned = "https://" + cleaned
    parsed = urllib.parse.urlparse(cleaned)
    parts = [p for p in parsed.path.split("/") if p]
    if parsed.path.endswith("/playlist") or "list=" in parsed.query:
        return cleaned
    if parts and parts[-1] in ("videos", "shorts", "streams", "live"):
        return cleaned
    return f"{parsed.scheme}://{parsed.netloc}/{'/'.join(parts)}/videos"


def check_yt_dlp() -> str:
    binary = shutil.which("yt-dlp")
    if not binary:
        raise RuntimeError("'yt-dlp' not found. Install it first (e.g. sudo pacman -S yt-dlp).")
    return binary


def extract_entries_recursive(node: dict[str, Any], out: list[dict[str, Any]]) -> None:
    entries = node.get("entries")
    if isinstance(entries, list):
        for item in entries:
            if isinstance(item, dict):
                extract_entries_recursive(item, out)
    elif node.get("id") and node.get("_type") != "playlist":
        out.append(node)


def fetch_channel_metadata(
    yt_dlp_bin: str,
    channel_url: str,
    recent_limit: int = 100,
    cancel_token: CancelToken | None = None,
) -> tuple[str, str, float, list[dict[str, Any]]]:
    if cancel_token and cancel_token.is_set():
        raise InterruptedError("Cancelled")

    target_url = normalize_channel_url(channel_url)
    cmd = [
        yt_dlp_bin,
        "--flat-playlist",
        "--dump-single-json",
        "--no-warnings",
        "--ignore-errors",
    ]
    if recent_limit > 0:
        cmd.extend(["--playlist-end", str(recent_limit)])
    cmd.append(target_url)

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if cancel_token:
        cancel_token.register_proc(proc)
    try:
        stdout, stderr = proc.communicate()
    finally:
        if cancel_token:
            cancel_token.register_proc(None)

    if cancel_token and cancel_token.is_set():
        raise InterruptedError("Cancelled")
    if proc.returncode != 0 and not stdout.strip():
        raise RuntimeError(stderr.strip() or f"Failed to read channel: {channel_url}")

    data = json.loads(stdout)
    raw_name = data.get("channel") or data.get("uploader") or data.get("title") or "YouTube Channel"
    channel_name = re.sub(r"\s*-\s*(Videos|Shorts|Live|Streams)$", "", str(raw_name), flags=re.IGNORECASE).strip()
    channel_slug = slugify(channel_name)

    raw_entries: list[dict[str, Any]] = []
    extract_entries_recursive(data, raw_entries)

    seen: set[str] = set()
    valid: list[dict[str, Any]] = []
    for entry in raw_entries:
        vid = str(entry.get("id") or "").strip()
        views = entry.get("view_count")
        if not vid or vid in seen or views is None:
            continue
        try:
            view_int = int(views)
        except (TypeError, ValueError):
            continue
        if view_int <= 0:
            continue
        seen.add(vid)

        thumbs = entry.get("thumbnails") or []
        fallback_urls: list[str] = []
        if isinstance(thumbs, list):
            sorted_thumbs = sorted(
                (t for t in thumbs if isinstance(t, dict) and t.get("url")),
                key=lambda t: (t.get("width") or 0) * (t.get("height") or 0),
                reverse=True,
            )
            fallback_urls = [str(t["url"]) for t in sorted_thumbs]

        valid.append(
            {
                "video_id": vid,
                "title": str(entry.get("title") or vid),
                "view_count": view_int,
                "duration": entry.get("duration"),
                "fallback_urls": fallback_urls,
            }
        )

    if not valid:
        raise RuntimeError(f"No videos with view count found for: {channel_name}")

    median_views = float(statistics.median(v["view_count"] for v in valid))
    if median_views <= 0:
        median_views = 1.0

    for item in valid:
        item["outlier_score"] = round(item["view_count"] / median_views, 2)

    return channel_name, channel_slug, median_views, valid


def select_videos(
    channel_name: str,
    channel_slug: str,
    entries: list[dict[str, Any]],
    top_n: int,
    bottom_n: int,
    analyze_all: bool = False,
) -> list[VideoRecord]:
    sorted_entries = sorted(entries, key=lambda x: x["outlier_score"], reverse=True)
    selected: list[tuple[dict[str, Any], str]] = []
    if analyze_all or (top_n + bottom_n >= len(sorted_entries)):
        mid = max(1, len(sorted_entries) // 2)
        for idx, item in enumerate(sorted_entries):
            selected.append((item, "top" if idx < mid else "bottom"))
    else:
        for item in sorted_entries[:top_n]:
            selected.append((item, "top"))
        if bottom_n > 0:
            for item in sorted_entries[-bottom_n:]:
                selected.append((item, "bottom"))

    return [
        VideoRecord(
            video_id=item["video_id"],
            channel_name=channel_name,
            channel_slug=channel_slug,
            title=item["title"],
            view_count=item["view_count"],
            duration=item.get("duration"),
            outlier_score=item["outlier_score"],
            group=group,
            thumb_rel_path=f"{channel_slug}/thumbs/{item['video_id']}.jpg",
            fallback_urls=item.get("fallback_urls") or [],
        )
        for item, group in selected
    ]


def download_thumbnail(
    record: VideoRecord,
    workspace: Path,
    cancel_token: CancelToken | None = None,
    timeout: int = 15,
) -> bool:
    if cancel_token and cancel_token.is_set():
        return False
    dest = workspace / record.thumb_rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1024:
        return True

    candidates = [f"https://i.ytimg.com/vi/{record.video_id}/{q}" for q in THUMBNAIL_QUALITIES]
    for url in record.fallback_urls:
        if url not in candidates:
            candidates.append(url)

    for url in candidates:
        if cancel_token and cancel_token.is_set():
            return False
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    continue
                raw = resp.read()
                if len(raw) < 2048 and "maxresdefault" in url:
                    continue
                if HAS_PILLOW:
                    try:
                        img = Image.open(io.BytesIO(raw)).convert("RGB")
                        img.save(dest, format="JPEG", quality=90)
                        return True
                    except Exception:
                        pass
                dest.write_bytes(raw)
                return True
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
            continue
    return False


def encode_image_bytes(raw: bytes, max_width: int = DEFAULT_IMAGE_WIDTH) -> str:
    if HAS_PILLOW:
        with Image.open(io.BytesIO(raw)) as img:
            img = img.convert("RGB")
            if img.width > max_width:
                ratio = max_width / float(img.width)
                new_h = max(1, int(img.height * ratio))
                img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85)
            return base64.b64encode(buf.getvalue()).decode("ascii")
    return base64.b64encode(raw).decode("ascii")


def encode_image_file(image_path: Path, max_width: int = DEFAULT_IMAGE_WIDTH) -> str:
    return encode_image_bytes(image_path.read_bytes(), max_width=max_width)
