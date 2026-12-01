# OpenYtAnalyzer
> [!NOTE]
> This project is still experimental and may not work 100% reliably. You might run into issues with API calls, local models, or especialy data analysis. Feel free to use or fork it as you like. I may push updates occasionally, and **Pull Requests (PRs)** are welcome.

Open-source, local-first YouTube channel intelligence and pre-publish thumbnail studio. Analyze outlier videos across any niche, compare multiple channels side by side, import YouTube Studio CSV exports for CTR/retention/revenue diagnostics, and A/B test candidate thumbnails before uploading.

Zero web frameworks required. Built on Python's standard library, `yt-dlp`, and vision-capable LLMs (local Ollama or cloud APIs).

## Features

- **Per-Channel & Cross-Channel Reports:** Normalize each channel against its own median views so large channels never distort smaller ones. Toggle individual channel reports, cross-channel comparison reports, or both.
- **Vision-Only Provider Support:** Works with local **Ollama** plus **OpenAI**, **Anthropic Claude**, **Gemini API**, **OpenRouter**, **Groq**, and **SambaNova Cloud**. Non-vision models are filtered out automatically, with free and paid models separated.
- **Smart Rate-Limit Pacing & Fail-Fast Abort:** Uses provider-specific request intervals (subtracting elapsed API latency) and immediately halts jobs with a clear error banner on auth/billing/quota exhaustion (`401/402/403` or hard `429`).
- **Instant Cancellation:** Active `yt-dlp` subprocesses and HTTP sockets are terminated immediately when clicking **Stop**.
- **YouTube Studio Analytics (CSV Import):** Drag and drop `Table data.csv` from YouTube Studio (English, Turkish, or Spanish exports) to diagnose **Hidden Gems** (high retention, low CTR), **Clickbait Traps** (high CTR, early drop-off), **Double-Down Winners**, Watch Time, AVD/APV, Returning Viewers, RPM/CPM, and Subscriber conversion.
- **Pre-Publish Lab:** Preview 2–4 candidate thumbnails in realistic Desktop and Mobile YouTube feeds (Dark & Light) and score them on Clarity, Contrast, Curiosity, Title Synergy, and Mobile Readability. Local Ollama evaluates 1 image per call for reliable 6GB VRAM execution.
- **Portable HTML Reports & i18n:** Export standalone HTML reports with base64-embedded thumbnails. Full interface, glossary, AI prompt, and report localization in **English**, **Turkish**, and **Spanish**.

## Project Structure

```text
OpenYtAnalyzer/
├── app.py                     # CLI entrypoint (starts local server + browser)
├── openytanalyzer/
│   ├── config.py              # Local config.json (chmod 600), provider catalog & pacing
│   ├── youtube.py             # yt-dlp metadata scraper, thumbnail downloader, CancelToken
│   ├── providers.py           # Vision-only LLM clients, fail-fast errors, pre-publish scoring
│   ├── analytics.py           # Per-channel stats, cross-channel comparison, Studio CSV engine
│   ├── reports.py             # Individual & comparison HTML reports + portable base64 export
│   └── server.py              # ThreadingHTTPServer REST API & background job worker
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Quick Start

### Arch Linux

```bash
sudo pacman -S python yt-dlp python-pillow
# Optional (for local vision inference on NVIDIA GPUs):
sudo pacman -S ollama-cuda
sudo systemctl enable --now ollama
ollama pull qwen3-vl:4b-instruct
```

### Other Linux / macOS / Windows

Install Python 3.10+, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp), and optionally `Pillow` (`pip install -r requirements.txt`).

### Run

```bash
python app.py
```

The app starts at `http://127.0.0.1:8765` and opens your default browser automatically.

Optional flags:

```bash
python app.py --port 9000 -o ./my_workspace --no-browser
```

## Exporting YouTube Studio CSV

1. Open **YouTube Studio** -> **Analytics** -> **Advanced Mode**.
2. Click **Export current view** -> **Comma-separated values (.csv)**.
3. Drop `Table data.csv` into the **Studio Analytics** tab.


## License

 MIT — see [LICENSE](LICENSE).

 > **Legal Notice:** OpenYtAnalyzer is an independent, open-source project and is not affiliated with, endorsed by, or connected to YouTube or Google LLC. Users are responsible for complying with YouTube's Terms of Service and applicable laws when using this tool.
