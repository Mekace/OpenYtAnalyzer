"""Local HTTP server, REST API, background worker with instant cancellation, and fail-fast quota handling."""

from __future__ import annotations

import base64
import concurrent.futures
import json
import mimetypes
import threading
import time
import urllib.parse
from dataclasses import asdict
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from . import analytics, config, providers, reports, youtube

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


class JobState:
    def __init__(self, workspace: Path) -> None:
        self.lock = threading.Lock()
        self.workspace = workspace
        self.running = False
        self.cancel_token = youtube.CancelToken()
        self.phase = "idle"
        self.message = "Ready"
        self.progress = 0
        self.total = 0
        self.current_item: dict[str, Any] | None = None
        self.logs: list[str] = []
        self.error: str | None = None
        self.provider = config.DEFAULT_PROVIDER
        self.model = config.DEFAULT_MODEL

    def log(self, text: str) -> None:
        with self.lock:
            ts = time.strftime("%H:%M:%S")
            self.logs.append(f"[{ts}] {text}")
            if len(self.logs) > 200:
                self.logs = self.logs[-200:]

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return {
                "running": self.running,
                "phase": self.phase,
                "message": self.message,
                "progress": self.progress,
                "total": self.total,
                "current_item": self.current_item,
                "logs": self.logs[-30:],
                "error": self.error,
                "provider": self.provider,
                "model": self.model,
            }


STATE = JobState(Path("openytanalyzer_data").resolve())


def load_studio_summary(workspace: Path, lang: str = "en") -> dict[str, Any]:
    sf = workspace / "studio_data.json"
    if not sf.exists():
        return {"has_studio": False}
    try:
        rows = json.loads(sf.read_text(encoding="utf-8"))
        analyses = analytics.load_existing_analyses(workspace / "analysis.jsonl")
        return analytics.compute_studio_analytics(rows, analyses=analyses, lang=lang)
    except Exception:
        return {"has_studio": False}


def load_saved_results(workspace: Path, lang: str = "en") -> dict[str, Any]:
    meta_file = workspace / "metadata.json"
    jsonl_file = workspace / "analysis.jsonl"
    studio = load_studio_summary(workspace, lang=lang)

    if not meta_file.exists() or not jsonl_file.exists():
        return {"has_data": False, "studio": studio}

    try:
        saved = json.loads(meta_file.read_text(encoding="utf-8"))
        records = [youtube.VideoRecord(**r) for r in saved.get("records", [])]
        channel_medians: dict[str, float] = saved.get("channel_medians", {})
        analyses = analytics.load_existing_analyses(jsonl_file)
        report_modes = saved.get("report_modes", {"individual": True, "comparison": True})

        by_slug: dict[str, list[youtube.VideoRecord]] = {}
        for rec in records:
            by_slug.setdefault(rec.channel_slug, []).append(rec)

        channels_out: dict[str, dict[str, Any]] = {}
        for slug, recs in by_slug.items():
            st = analytics.compute_channel_stats(recs, analyses, lang=lang)
            if st["total"] == 0:
                continue
            pb_path = workspace / f"playbook_{slug}.json"
            pb = json.loads(pb_path.read_text(encoding="utf-8")) if pb_path.exists() else {}
            cname = recs[0].channel_name
            rep_name = f"report_{slug}.html"
            channels_out[slug] = {
                "slug": slug,
                "channel_name": cname,
                "median_views": int(channel_medians.get(cname, 0)),
                "stats": st,
                "playbook": pb,
                "report_file": rep_name if (workspace / rep_name).exists() else None,
            }

        if not channels_out:
            return {"has_data": False, "studio": studio}

        comparison_out = None
        if len(channels_out) >= 2 and report_modes.get("comparison", True):
            cmp_stats = analytics.compute_comparison_stats(channels_out, channel_medians, lang=lang)
            cmp_pb_path = workspace / "playbook_comparison.json"
            cmp_pb = json.loads(cmp_pb_path.read_text(encoding="utf-8")) if cmp_pb_path.exists() else {}
            comparison_out = {
                "stats": cmp_stats,
                "playbook": cmp_pb,
                "report_file": "comparison_report.html" if (workspace / "comparison_report.html").exists() else None,
            }

        return {
            "has_data": True,
            "channels": channels_out,
            "comparison": comparison_out,
            "report_modes": report_modes,
            "labels": analytics.get_labels(lang),
            "studio": studio,
        }
    except Exception as exc:
        return {"has_data": False, "studio": studio, "error": str(exc)}


def run_analysis_worker(params: dict[str, Any]) -> None:
    workspace = STATE.workspace
    cfg = config.load_config(workspace)

    urls: list[str] = [u.strip() for u in params.get("urls", []) if u.strip()]
    lang = config.norm_lang(params.get("language") or cfg["language"])
    provider = (params.get("provider") or cfg["provider"]).strip()
    model = (params.get("model") or cfg["model"]).strip()
    disable_thinking = bool(params.get("disable_thinking", cfg["disable_thinking"]))
    ollama_url = cfg["ollama_url"]
    api_key = cfg["api_keys"].get(provider, "")
    recent = max(0, int(params.get("recent", 100)))
    top_n = max(1, int(params.get("top", 15)))
    bottom_n = max(0, int(params.get("bottom", 15)))
    report_only = bool(params.get("report_only", False))
    gen_individual = bool(params.get("generate_individual", True))
    gen_comparison = bool(params.get("generate_comparison", True))

    if not gen_individual and not gen_comparison:
        gen_individual = True

    cfg["provider"] = provider
    cfg["model"] = model
    cfg["disable_thinking"] = disable_thinking
    cfg["language"] = lang
    config.save_config(workspace, cfg)

    with STATE.lock:
        STATE.provider = provider
        STATE.model = model
        STATE.running = True
        STATE.cancel_token.reset()
        STATE.error = None
        STATE.logs = []
        STATE.progress = 0
        STATE.total = 0
        STATE.current_item = None

    workspace.mkdir(parents=True, exist_ok=True)
    meta_file = workspace / "metadata.json"
    jsonl_file = workspace / "analysis.jsonl"

    try:
        if provider not in config.PROVIDERS:
            raise providers.FatalProviderError(f"Unsupported provider: {provider}")
        if config.PROVIDERS[provider]["needs_key"] and not api_key:
            raise providers.FatalProviderError(f"{config.PROVIDERS[provider]['name']} API key is missing. Add it in Settings -> API.")

        if report_only:
            if not meta_file.exists() or not jsonl_file.exists():
                raise RuntimeError("No existing analysis data found.")
            saved = json.loads(meta_file.read_text(encoding="utf-8"))
            records = [youtube.VideoRecord(**r) for r in saved["records"]]
            channel_medians = saved.get("channel_medians", {})
        else:
            if not urls:
                raise RuntimeError("Add at least one YouTube channel URL.")

            yt_dlp_bin = youtube.check_yt_dlp()
            records = []
            channel_medians: dict[str, float] = {}

            with STATE.lock:
                STATE.phase = "scanning"
                STATE.message = "Scanning channels..."
                STATE.total = len(urls)
                STATE.progress = 0

            for idx, url in enumerate(urls, start=1):
                if STATE.cancel_token.is_set():
                    raise InterruptedError("Cancelled")
                STATE.log(f"Scanning: {url}")
                cname, cslug, median_views, entries = youtube.fetch_channel_metadata(
                    yt_dlp_bin, url, recent, cancel_token=STATE.cancel_token
                )
                channel_medians[cname] = median_views
                picked = youtube.select_videos(cname, cslug, entries, top_n, bottom_n)
                records.extend(picked)
                STATE.log(f"{cname}: {len(entries)} videos, median {analytics.fmt_views(int(median_views))}, {len(picked)} selected.")
                with STATE.lock:
                    STATE.progress = idx

            if not records:
                raise RuntimeError("No videos with view count found.")

            meta_file.write_text(
                json.dumps(
                    {
                        "provider": provider,
                        "model": model,
                        "channel_medians": channel_medians,
                        "report_modes": {"individual": gen_individual, "comparison": gen_comparison},
                        "records": [asdict(r) for r in records],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            with STATE.lock:
                STATE.phase = "downloading"
                STATE.message = "Downloading thumbnails..."
                STATE.total = len(records)
                STATE.progress = 0

            done_dl = 0
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
                futs = [ex.submit(youtube.download_thumbnail, rec, workspace, STATE.cancel_token) for rec in records]
                for fut in concurrent.futures.as_completed(futs):
                    if STATE.cancel_token.is_set():
                        raise InterruptedError("Cancelled")
                    fut.result()
                    done_dl += 1
                    with STATE.lock:
                        STATE.progress = done_dl
            STATE.log(f"{done_dl}/{len(records)} thumbnails ready.")

            analyses = analytics.load_existing_analyses(jsonl_file)
            pending = [rec for rec in records if rec.video_id not in analyses and (workspace / rec.thumb_rel_path).exists()]
            min_interval = config.get_min_interval(provider, model)

            with STATE.lock:
                STATE.phase = "analyzing"
                STATE.message = f"{config.PROVIDERS[provider]['name']} · {model}"
                STATE.total = len(records)
                STATE.progress = len(records) - len(pending)

            if pending:
                with jsonl_file.open("a", encoding="utf-8") as fh:
                    for rec in pending:
                        if STATE.cancel_token.is_set():
                            raise InterruptedError("Cancelled")
                        with STATE.lock:
                            STATE.current_item = {
                                "title": rec.title,
                                "channel_name": rec.channel_name,
                                "outlier_score": rec.outlier_score,
                                "thumb": f"/thumbs/{rec.thumb_rel_path}",
                            }
                        t0 = time.monotonic()
                        img_b64 = youtube.encode_image_file(workspace / rec.thumb_rel_path)
                        try:
                            res = providers.call_llm(
                                provider=provider,
                                model=model,
                                prompt=providers.build_vision_prompt(rec, lang=lang),
                                schema=providers.THUMBNAIL_SCHEMA,
                                image_b64=img_b64,
                                api_key=api_key,
                                ollama_url=ollama_url,
                                disable_thinking=disable_thinking,
                                cancel_token=STATE.cancel_token,
                                on_wait=STATE.log,
                            )
                            res["video_id"] = rec.video_id
                            fh.write(json.dumps(res, ensure_ascii=False) + "\n")
                            fh.flush()
                            analyses[rec.video_id] = res
                            STATE.log(f"{rec.channel_name} | {rec.outlier_score:.2f}x | {res.get('hook_type', '')} ({time.monotonic() - t0:.1f}s)")
                        except (providers.FatalProviderError, InterruptedError):
                            raise
                        except Exception as exc:
                            STATE.log(f"Skipped ({rec.video_id}): {exc}")

                        with STATE.lock:
                            STATE.progress += 1

                        # Subtract elapsed API time from min_interval so slow calls never double-wait
                        elapsed = time.monotonic() - t0
                        remaining = min_interval - elapsed
                        if remaining > 0.05:
                            if STATE.cancel_token.wait(remaining):
                                raise InterruptedError("Cancelled")

        # Synthesize per-channel & comparison reports
        if STATE.cancel_token.is_set():
            raise InterruptedError("Cancelled")

        with STATE.lock:
            STATE.phase = "synthesizing"
            STATE.message = "Building reports..."
            STATE.current_item = None

        analyses = analytics.load_existing_analyses(jsonl_file)
        studio_summary = load_studio_summary(workspace, lang=lang)
        by_slug: dict[str, list[youtube.VideoRecord]] = {}
        for rec in records:
            by_slug.setdefault(rec.channel_slug, []).append(rec)

        per_channel_data: dict[str, dict[str, Any]] = {}
        for slug, recs in by_slug.items():
            if STATE.cancel_token.is_set():
                raise InterruptedError("Cancelled")
            st = analytics.compute_channel_stats(recs, analyses, lang=lang)
            if st["total"] == 0:
                continue
            cname = recs[0].channel_name
            per_channel_data[slug] = {"channel_name": cname, "stats": st}
            if gen_individual or len(by_slug) == 1:
                STATE.log(f"Synthesizing playbook: {cname}")
                pb = analytics.synthesize_channel_playbook(
                    cname, st, provider, model, api_key, ollama_url, disable_thinking, lang, STATE.cancel_token, studio_summary
                )
                (workspace / f"playbook_{slug}.json").write_text(json.dumps(pb, ensure_ascii=False, indent=2), encoding="utf-8")
                html_doc = reports.render_channel_report(
                    cname, channel_medians.get(cname, 0), st, pb, f"{provider}/{model}", lang=lang
                )
                (workspace / f"report_{slug}.html").write_text(html_doc, encoding="utf-8")

        if not per_channel_data:
            raise RuntimeError("No analyzed thumbnails available to build a report.")

        if len(per_channel_data) >= 2 and gen_comparison:
            STATE.log("Synthesizing cross-channel comparison...")
            cmp_stats = analytics.compute_comparison_stats(per_channel_data, channel_medians, lang=lang)
            cmp_pb = analytics.synthesize_comparison_playbook(
                cmp_stats, provider, model, api_key, ollama_url, disable_thinking, lang, STATE.cancel_token
            )
            (workspace / "playbook_comparison.json").write_text(json.dumps(cmp_pb, ensure_ascii=False, indent=2), encoding="utf-8")
            cmp_html = reports.render_comparison_report(cmp_stats, cmp_pb, f"{provider}/{model}", lang=lang)
            (workspace / "comparison_report.html").write_text(cmp_html, encoding="utf-8")

        with STATE.lock:
            STATE.phase = "done"
            STATE.message = "Done"
            STATE.running = False
        STATE.log("All requested reports are ready.")

    except InterruptedError:
        with STATE.lock:
            STATE.phase = "cancelled"
            STATE.message = "Stopped by user."
            STATE.running = False
            STATE.current_item = None
        STATE.log("Stopped immediately.")
    except Exception as exc:
        with STATE.lock:
            STATE.phase = "error"
            STATE.error = str(exc)
            STATE.message = "Stopped due to error"
            STATE.running = False
            STATE.current_item = None
        STATE.log(f"ABORTED: {exc}")


class AppHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_bytes(
        self,
        raw: bytes,
        content_type: str,
        status: int = HTTPStatus.OK,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._send_bytes((STATIC_DIR / "index.html").read_bytes(), "text/html; charset=utf-8")
            return
        if path == "/styles.css":
            self._send_bytes((STATIC_DIR / "styles.css").read_bytes(), "text/css; charset=utf-8")
            return
        if path == "/app.js":
            self._send_bytes((STATIC_DIR / "app.js").read_bytes(), "application/javascript; charset=utf-8")
            return

        if path == "/api/config":
            cfg = config.load_config(STATE.workspace)
            self._send_json({
                "language": cfg["language"],
                "provider": cfg["provider"],
                "model": cfg["model"],
                "disable_thinking": cfg["disable_thinking"],
                "ollama_url": cfg["ollama_url"],
                "key_status": {p: bool(cfg["api_keys"].get(p)) for p in config.CLOUD_PROVIDERS},
            })
            return

        if path == "/api/models":
            qs = urllib.parse.parse_qs(parsed.query)
            provider = (qs.get("provider") or [config.DEFAULT_PROVIDER])[0]
            cfg = config.load_config(STATE.workspace)
            self._send_json(providers.fetch_vision_models(provider, cfg["api_keys"].get(provider, ""), cfg["ollama_url"]))
            return

        if path == "/api/status":
            self._send_json(STATE.snapshot())
            return

        if path == "/api/results":
            qs = urllib.parse.parse_qs(parsed.query)
            cfg = config.load_config(STATE.workspace)
            lang = (qs.get("lang") or [cfg["language"]])[0]
            self._send_json(load_saved_results(STATE.workspace, lang=lang))
            return

        if path == "/api/download-report":
            qs = urllib.parse.parse_qs(parsed.query)
            fname = Path((qs.get("file") or ["comparison_report.html"])[0]).name
            portable = reports.build_portable_html(STATE.workspace, fname)
            if portable is None:
                self._send_bytes(b"Report not found.", "text/plain; charset=utf-8", HTTPStatus.NOT_FOUND)
                return
            out_name = f"openytanalyzer_{fname.replace('.html', '')}_{datetime.now().strftime('%Y%m%d')}.html"
            self._send_bytes(portable, "text/html; charset=utf-8", extra_headers={"Content-Disposition": f'attachment; filename="{out_name}"'})
            return

        if path.startswith("/reports/"):
            fname = Path(urllib.parse.unquote(path[len("/reports/"):])).name
            target = (STATE.workspace / fname).resolve()
            if target.is_file() and target.parent == STATE.workspace.resolve():
                self._send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                return
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        if path.startswith("/thumbs/") or "/thumbs/" in path:
            rel = urllib.parse.unquote(path[len("/thumbs/"):] if path.startswith("/thumbs/") else path.lstrip("/"))
            target = (STATE.workspace / rel).resolve()
            try:
                target.relative_to(STATE.workspace.resolve())
            except ValueError:
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            if not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            ctype, _ = mimetypes.guess_type(str(target))
            self._send_bytes(target.read_bytes(), ctype or "image/jpeg")
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/config":
            cfg = config.load_config(STATE.workspace)
            if "language" in payload:
                cfg["language"] = config.norm_lang(payload["language"])
            if "provider" in payload and payload["provider"] in config.PROVIDERS:
                cfg["provider"] = str(payload["provider"])
            if "model" in payload:
                cfg["model"] = str(payload["model"])
            if "disable_thinking" in payload:
                cfg["disable_thinking"] = bool(payload["disable_thinking"])
            if "ollama_url" in payload and str(payload["ollama_url"]).strip():
                cfg["ollama_url"] = str(payload["ollama_url"]).strip()
            for p, k in (payload.get("api_keys") or {}).items():
                if p in config.CLOUD_PROVIDERS and str(k).strip():
                    cfg["api_keys"][p] = str(k).strip()
            for p in payload.get("clear_keys") or []:
                if p in config.CLOUD_PROVIDERS:
                    cfg["api_keys"][p] = ""
            config.save_config(STATE.workspace, cfg)
            self._send_json({"saved": True})
            return

        if parsed.path == "/api/studio-csv":
            rows = analytics.parse_studio_csv(str(payload.get("csv") or ""))
            if not rows:
                self._send_json({"error": "No valid YouTube Studio rows found in CSV."}, HTTPStatus.BAD_REQUEST)
                return
            (STATE.workspace / "studio_data.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json({"saved": True, "count": len(rows)})
            return

        if parsed.path == "/api/studio-sample":
            rows = analytics.parse_studio_csv(analytics.generate_sample_studio_csv())
            (STATE.workspace / "studio_data.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json({"saved": True, "count": len(rows)})
            return

        if parsed.path == "/api/studio-clear":
            sf = STATE.workspace / "studio_data.json"
            if sf.exists():
                sf.unlink()
            self._send_json({"cleared": True})
            return

        if parsed.path == "/api/prepublish":
            cfg = config.load_config(STATE.workspace)
            title = str(payload.get("title") or "").strip()
            raw_cands = payload.get("candidates") or []
            if not title or len(raw_cands) < 2:
                self._send_json({"error": "Provide a draft title and at least 2 candidate thumbnails."}, HTTPStatus.BAD_REQUEST)
                return
            provider = str(payload.get("provider") or cfg["provider"])
            model = str(payload.get("model") or cfg["model"])
            lang = config.norm_lang(payload.get("language") or cfg["language"])
            disable_thinking = bool(payload.get("disable_thinking", cfg["disable_thinking"]))

            max_w = 480 if provider == "ollama" else 640
            prepared = []
            for idx, c in enumerate(raw_cands[:4]):
                data_url = str(c.get("data_url") or "")
                b64_part = data_url.split(",", 1)[1] if "," in data_url else data_url
                try:
                    raw_img = base64.b64decode(b64_part)
                    prepared.append({"name": str(c.get("name") or f"Candidate {idx + 1}"), "b64": youtube.encode_image_bytes(raw_img, max_width=max_w)})
                except Exception:
                    continue
            if len(prepared) < 2:
                self._send_json({"error": "Could not decode candidate images."}, HTTPStatus.BAD_REQUEST)
                return

            try:
                result = providers.evaluate_prepublish_candidates(
                    title=title,
                    candidates=prepared,
                    provider=provider,
                    model=model,
                    api_key=cfg["api_keys"].get(provider, ""),
                    ollama_url=cfg["ollama_url"],
                    disable_thinking=disable_thinking,
                    lang=lang,
                )
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
            return

        if parsed.path == "/api/start":
            if STATE.running:
                self._send_json({"error": "An analysis job is already running."}, HTTPStatus.CONFLICT)
                return
            t = threading.Thread(target=run_analysis_worker, args=(payload,), daemon=True)
            t.start()
            self._send_json({"started": True})
            return

        if parsed.path == "/api/cancel":
            STATE.cancel_token.cancel()
            self._send_json({"cancelling": True})
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def create_server(host: str, port: int, workspace: Path) -> ThreadingHTTPServer:
    STATE.workspace = workspace.expanduser().resolve()
    STATE.workspace.mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer((host, port), AppHandler)
