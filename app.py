#!/usr/bin/env python3
"""
AI Support Copilot Toolkit — Local Studio Server (Zero Dependencies)

Double-click `start.bat` (Windows) or run `python app.py` to launch the full
visual Cockpit + Knowledge Base Studio in your browser at http://127.0.0.1:8765.

- Edit, add, or drag-and-drop SOP flows visually (auto-saves to flows/*.md)
- Build & edit 3-click Flow Wizard decision trees without touching JSON
- Manage English reply macros + hotkeys (auto-syncs .ahk, Espanso, LLM prompt)
- 100% local (127.0.0.1 only), zero third-party packages required.
"""

from __future__ import annotations

import json
import mimetypes
import re
import socket
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))

import sync  # noqa: E402

COCKPIT_DIR = ROOT / "cockpit"
DOWNLOADABLE_EXPORTS = {
    "support_macros.ahk": sync.AHK_FILE,
    "espanso_support.yml": sync.ESPANSO_FILE,
    "support_system_prompt.txt": sync.PROMPT_FILE,
}


def slugify_filename(name: str) -> str:
    base = name.strip().lower()
    if base.endswith(".md"):
        base = base[:-3]
    slug = re.sub(r"[^a-z0-9_-]+", "_", base).strip("_")
    if not slug or slug.upper() == "INDEX":
        slug = "custom_flow"
    return f"{slug}.md"


def resolve_flow_path(file_name: str) -> Path | None:
    clean = Path(file_name).name
    if not clean.endswith(".md") or clean.upper() == "INDEX.MD":
        return None
    target = (sync.FLOWS_DIR / clean).resolve()
    try:
        target.relative_to(sync.FLOWS_DIR.resolve())
    except ValueError:
        return None
    return target


def build_state_payload(sync_stats: dict | None = None) -> dict:
    macros = sync.parse_macros(sync.MACROS_FILE)
    flows = sync.parse_flows(sync.FLOWS_DIR)
    flow_files = sync.list_flow_files(sync.FLOWS_DIR)
    wizard = sync.load_wizard(sync.WIZARD_FILE)
    return {
        "studioMode": True,
        "syncedAt": (sync_stats or {}).get("syncedAt", ""),
        "stats": sync_stats,
        "macros": macros,
        "flows": flows,
        "flowFiles": flow_files,
        "wizard": wizard,
        "exports": [
            {"id": key, "exists": path.exists(), "size": path.stat().st_size if path.exists() else 0}
            for key, path in DOWNLOADABLE_EXPORTS.items()
        ],
    }


def format_flow_markdown(title: str, tag: str, content: str) -> str:
    body = content.strip()
    # Update or prepend tag comment cleanly
    body = re.sub(r"<!--\s*tag:.*?-->\s*", "", body)
    tag_line = f"<!-- tag: {tag.strip()} -->\n" if tag.strip() else ""
    if not re.match(r"^#\s+", body):
        title_line = f"# {title.strip() or 'Support SOP'}\n\n"
        # If user pasted plain text without any ## section, wrap in a clean ## Overview section
        if not re.search(r"(?m)^##\s+", body):
            body = f"## 1. {title.strip() or 'Procedure'}\n{body}"
        return f"{tag_line}{title_line}{body}\n"
    return f"{tag_line}{body}\n"


class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Keep console clean
        pass

    def _send_json(self, data: dict, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0 or length > 5_000_000:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/state":
            stats = sync.run_sync()
            self._send_json(build_state_payload(stats))
            return

        if path.startswith("/api/download/"):
            artifact = path.split("/api/download/", 1)[1]
            target = DOWNLOADABLE_EXPORTS.get(artifact)
            if not target or not target.exists():
                self._send_json({"error": "Export not found"}, HTTPStatus.NOT_FOUND)
                return
            raw = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", f'attachment; filename="{artifact}"')
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        # Serve static files from cockpit/
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (COCKPIT_DIR / rel).resolve()
        try:
            file_path.relative_to(COCKPIT_DIR.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN)
            return

        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/javascript":
            ctype += "; charset=utf-8"

        raw = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        try:
            body = self._read_json()
        except (ValueError, UnicodeDecodeError):
            self._send_json({"error": "Invalid JSON body"}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/sync":
            stats = sync.run_sync()
            self._send_json(build_state_payload(stats))
            return

        if path == "/api/flow/save":
            title = str(body.get("title", "")).strip()
            tag = str(body.get("tag", "General")).strip() or "General"
            content = str(body.get("content", "")).strip()
            req_name = str(body.get("fileName", "")).strip()

            if not content:
                self._send_json({"error": "Flow content cannot be empty"}, HTTPStatus.BAD_REQUEST)
                return

            file_name = slugify_filename(req_name or title or "custom_flow")
            target = resolve_flow_path(file_name)
            if not target:
                self._send_json({"error": "Invalid file name"}, HTTPStatus.BAD_REQUEST)
                return

            formatted = format_flow_markdown(title or file_name[:-3].replace("_", " ").title(), tag, content)
            target.write_text(formatted, encoding="utf-8")
            stats = sync.run_sync()
            payload = build_state_payload(stats)
            payload["savedFile"] = file_name
            self._send_json(payload)
            return

        if path == "/api/flow/delete":
            file_name = str(body.get("fileName", "")).strip()
            target = resolve_flow_path(file_name)
            if not target or not target.exists():
                self._send_json({"error": "Flow file not found"}, HTTPStatus.NOT_FOUND)
                return
            target.unlink()
            stats = sync.run_sync()
            self._send_json(build_state_payload(stats))
            return

        if path == "/api/macros/save":
            macros = body.get("macros")
            if not isinstance(macros, list):
                self._send_json({"error": "macros must be a list"}, HTTPStatus.BAD_REQUEST)
                return
            sync.save_macros_markdown(macros)
            stats = sync.run_sync()
            self._send_json(build_state_payload(stats))
            return

        if path == "/api/wizard/save":
            wizard = body.get("wizard")
            if not isinstance(wizard, dict) or not isinstance(wizard.get("categories"), list):
                self._send_json({"error": "Invalid wizard payload"}, HTTPStatus.BAD_REQUEST)
                return
            sync.WIZARD_FILE.write_text(
                json.dumps(wizard, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            stats = sync.run_sync()
            self._send_json(build_state_payload(stats))
            return

        self._send_json({"error": "Unknown endpoint"}, HTTPStatus.NOT_FOUND)


def find_free_port(preferred: int = 8765) -> int:
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return preferred


def main() -> None:
    stats = sync.run_sync()
    port = find_free_port(8765)
    url = f"http://127.0.0.1:{port}"
    server = ThreadingHTTPServer(("127.0.0.1", port), StudioHandler)

    print("=" * 64)
    print("  AI Support Copilot Studio — Running Locally")
    print(f"  URL:    {url}")
    print(f"  Synced: {stats['macrosCount']} macros, {stats['flowsCount']} flow cards, {stats['wizardCategories']} wizard groups")
    print("  Press Ctrl+C in this window to stop.")
    print("=" * 64)

    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Studio server...")
        server.server_close()


if __name__ == "__main__":
    main()
