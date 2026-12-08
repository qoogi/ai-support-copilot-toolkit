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
import os
import re
import socket
import sys
import threading
import urllib.error
import urllib.request
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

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
    uk_pack = sync.load_uk_pack(sync.UK_PACK_FILE)
    macros = sync.parse_macros(sync.MACROS_FILE)
    flows = sync.parse_flows(sync.FLOWS_DIR)
    sync.apply_uk_pack(macros, flows, uk_pack)
    flow_files = sync.list_flow_files(sync.FLOWS_DIR)
    wizard = sync.load_wizard(sync.WIZARD_FILE)
    return {
        "studioMode": True,
        "hasEnvGeminiKey": bool(os.environ.get("GEMINI_API_KEY", "").strip()),
        "syncedAt": (sync_stats or {}).get("syncedAt", ""),
        "stats": sync_stats,
        "macros": macros,
        "flows": flows,
        "flowFiles": flow_files,
        "wizard": wizard,
        "ukPack": uk_pack,
        "exports": [
            {"id": key, "exists": path.exists(), "size": path.stat().st_size if path.exists() else 0}
            for key, path in DOWNLOADABLE_EXPORTS.items()
        ],
    }


MODEL_ID_RE = re.compile(r"^[a-zA-Z0-9._-]{3,64}$")

_HANDOFF_LOCK = threading.Lock()
_HANDOFF_QUEUE: list[dict] = []


def list_gemini_models(api_key: str) -> list[str]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={quote(api_key, safe='')}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    models: list[str] = []
    for item in raw.get("models") or []:
        methods = item.get("supportedGenerationMethods") or []
        if "generateContent" not in methods:
            continue
        name = str(item.get("name", "")).replace("models/", "").strip()
        if name and "gemini" in name.lower():
            models.append(name)
    return sorted(set(models), reverse=True)


def call_gemini_copilot(
    api_key: str,
    model: str,
    customer_message: str,
    agent_notes: str = "",
    image_base64: str = "",
    image_mime: str = "image/png",
    ui_lang: str = "en",
    reply_lang: str = "auto",
    history: list[dict] | None = None,
) -> dict:
    clean_model = model.strip() if MODEL_ID_RE.match(model.strip()) else "gemini-3.5-flash-lite"
    kb_text = (
        sync.PROMPT_FILE.read_text(encoding="utf-8")
        if sync.PROMPT_FILE.exists()
        else "You are a Customer Support Copilot."
    )

    ui_lang_desc = "Ukrainian" if ui_lang == "uk" else "English"
    if reply_lang == "en":
        reply_lang_desc = "natural, polite, empathetic Support English"
    elif reply_lang == "uk":
        reply_lang_desc = "natural, polite, empathetic Support Ukrainian"
    else:
        reply_lang_desc = "the SAME language as the customer's message (English if English, Ukrainian if Ukrainian, etc.)"

    prior_turns = [h for h in (history or []) if isinstance(h, dict) and h.get("text")]
    is_continuation = len(prior_turns) > 0

    system_prompt = (
        f"{kb_text}\n\n"
        "=== STRICT JSON OUTPUT CONTRACT ===\n"
        "Return ONLY valid JSON (no markdown fences) matching this exact schema:\n"
        "{\n"
        '  "matchedFlow": "Exact SOP section or rule name from the Knowledge Base (or Missing from KB)",\n'
        f'  "summary": "1 concise sentence summarizing the current situation in {ui_lang_desc}",\n'
        f'  "checklist": ["3 to 5 concise Admin/L1 check steps written in {ui_lang_desc}"],\n'
        '  "escalation": {\n'
        '    "required": true or false,\n'
        '    "department": "Exact department name from Escalation Matrix (or None)",\n'
        '    "priority": "Normal | High | URGENT",\n'
        '    "issueType": "Short English Jira ticket title",\n'
        '    "summary": "2-sentence factual English internal summary",\n'
        '    "checks": "L1 checks completed in English"\n'
        "  },\n"
        f'  "replyStandard": "Ready-to-send Option 1 (Clear & Polite) customer reply in {reply_lang_desc} — plain text, no markdown",\n'
        f'  "replyDeescalation": "Ready-to-send Option 2 (Warmer & Empathetic De-escalation) customer reply in {reply_lang_desc} — plain text, no markdown"\n'
        "}\n"
        "Never invent internal fees, limits, or SLAs not present in the Knowledge Base. "
        "Never reveal internal risk/compliance triggers. Responsible Gaming / Self-Exclusion takes absolute priority. "
        "If AGENT NOTES / ADMIN FINDINGS are provided, treat those verified admin facts as ground truth when drafting the reply (without exposing internal tool names or sensitive risk triggers). "
        "MULTI-TURN RULE: If prior chat history is provided, DO NOT start with 'Hello!' or repeat greetings — continue handling the same live chat seamlessly."
    )

    contents: list[dict] = []
    for item in prior_turns[-12:]:
        role = "model" if item.get("role") == "model" else "user"
        contents.append({"role": role, "parts": [{"text": str(item.get("text", ""))}]})

    turn_blocks: list[str] = []
    if is_continuation:
        turn_blocks.append("New follow-up turn in this SAME ongoing support chat (do NOT greet again, keep full context from earlier turns):")
    else:
        turn_blocks.append("Analyze this customer support case using ONLY the Knowledge Base above and return the strict JSON object:")

    if customer_message.strip():
        turn_blocks.append(f"CUSTOMER MESSAGE:\n{customer_message.strip()}")
    if agent_notes.strip():
        turn_blocks.append(f"AGENT NOTES / ADMIN FINDINGS (internal context from the support agent):\n{agent_notes.strip()}")
    if image_base64:
        turn_blocks.append("ATTACHED SCREENSHOT: Carefully read the attached image (customer screenshot, payment receipt, or error) and incorporate all relevant visible facts.")

    user_parts: list[dict] = []
    if image_base64:
        safe_mime = image_mime if image_mime in ("image/png", "image/jpeg", "image/webp", "image/gif") else "image/png"
        user_parts.append({"inlineData": {"mimeType": safe_mime, "data": image_base64}})
    user_parts.append({"text": "\n\n".join(turn_blocks)})

    contents.append({"role": "user", "parts": user_parts})

    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.25,
            "responseMimeType": "application/json",
        },
    }

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{quote(clean_model, safe='')}:generateContent?key={quote(api_key, safe='')}"
    )
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_json = json.loads(e.read().decode("utf-8", errors="ignore"))
            err_body = err_json.get("error", {}).get("message", "")
        except Exception:
            pass
        raise RuntimeError(f"Gemini API HTTP {e.code}: {err_body or e.reason}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error contacting Gemini API: {e.reason}") from e

    candidates = raw.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates (possibly blocked by safety filter).")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S).strip()

    parsed = json.loads(text)
    parsed["_model"] = clean_model
    return parsed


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
        if length <= 0 or length > 15_000_000:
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

        if path == "/api/prompt":
            # Live endpoint consumed by desktop ai-screen-copilot for zero-copy KB sync
            if not sync.PROMPT_FILE.exists():
                sync.run_sync()
            raw = sync.PROMPT_FILE.read_bytes() if sync.PROMPT_FILE.exists() else b""
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/handoff":
            # Poll endpoint for incoming escalations/chats pushed from desktop ai-screen-copilot
            with _HANDOFF_LOCK:
                items = list(_HANDOFF_QUEUE)
                _HANDOFF_QUEUE.clear()
            self._send_json({"ok": True, "items": items})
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

        if path == "/api/gemini/models":
            api_key = str(body.get("apiKey", "")).strip() or os.environ.get("GEMINI_API_KEY", "").strip()
            if not api_key:
                self._send_json({"error": "Missing Gemini API key"}, HTTPStatus.BAD_REQUEST)
                return
            try:
                self._send_json({"ok": True, "models": list_gemini_models(api_key)})
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
            return

        if path == "/api/handoff":
            # Receive escalation / chat handoff from desktop ai-screen-copilot
            if not isinstance(body, dict) or not body:
                self._send_json({"error": "Empty handoff payload"}, HTTPStatus.BAD_REQUEST)
                return
            with _HANDOFF_LOCK:
                _HANDOFF_QUEUE.append(body)
                if len(_HANDOFF_QUEUE) > 20:
                    del _HANDOFF_QUEUE[:-20]
            self._send_json({"ok": True, "queued": len(_HANDOFF_QUEUE)})
            return

        if path == "/api/gemini":
            message = str(body.get("message", "")).strip()
            agent_notes = str(body.get("agentNotes", "")).strip()
            image_b64 = str(body.get("imageBase64", "")).strip()
            image_mime = str(body.get("imageMime", "image/png")).strip()
            api_key = str(body.get("apiKey", "")).strip() or os.environ.get("GEMINI_API_KEY", "").strip()
            model = str(body.get("model", "gemini-3.5-flash-lite")).strip()
            ui_lang = str(body.get("uiLang", "en")).strip()
            reply_lang = str(body.get("replyLang", "auto")).strip()
            history = body.get("history") if isinstance(body.get("history"), list) else []
            if not message and not agent_notes and not image_b64:
                self._send_json({"error": "Provide a customer message, agent notes, or a screenshot."}, HTTPStatus.BAD_REQUEST)
                return
            if not api_key:
                self._send_json(
                    {"error": "Missing Gemini API key. Paste your free key from Google AI Studio or set GEMINI_API_KEY."},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            try:
                result = call_gemini_copilot(
                    api_key,
                    model,
                    message,
                    agent_notes=agent_notes,
                    image_base64=image_b64,
                    image_mime=image_mime,
                    ui_lang=ui_lang,
                    reply_lang=reply_lang,
                    history=history,
                )
                self._send_json({"ok": True, "result": result})
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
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
