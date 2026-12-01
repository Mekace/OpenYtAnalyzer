#!/usr/bin/env python3
"""Entrypoint for OpenYtAnalyzer local web interface."""

from __future__ import annotations

import argparse
import threading
import webbrowser
from pathlib import Path

from openytanalyzer.server import create_server


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenYtAnalyzer — Open-source YouTube Channel & Thumbnail Intelligence.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    parser.add_argument("-o", "--output", type=Path, default=Path("openytanalyzer_data"), help="Workspace data directory")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser automatically")
    args = parser.parse_args()

    server = create_server(args.host, args.port, args.output)
    url = f"http://{args.host}:{args.port}"
    print(f"OpenYtAnalyzer running at {url}")
    print(f"Data directory: {args.output.expanduser().resolve()}")
    print("Press Ctrl+C to stop")

    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
