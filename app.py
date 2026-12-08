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

import base64
import io
import json
import mimetypes
import os
import quopri
import re
import socket
import sys
import threading
import urllib.error
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
import zipfile
from html import unescape as html_unescape
from html.parser import HTMLParser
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


CYRILLIC_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "є": "ye",
    "ж": "zh", "з": "z", "и": "y", "і": "i", "ї": "yi", "й": "y", "к": "k", "л": "l",
    "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ь": "", "ю": "yu",
    "я": "ya", "ё": "yo", "ы": "y", "э": "e", "ъ": "",
}


def transliterate_cyrillic(text: str) -> str:
    return "".join(CYRILLIC_MAP.get(ch, ch) for ch in text.lower())


def slugify_filename(name: str) -> str:
    base = name.strip().lower()
    for ext in (".md", ".markdown", ".txt", ".html", ".htm", ".docx", ".doc"):
        if base.endswith(ext):
            base = base[: -len(ext)]
            break
    base = transliterate_cyrillic(base)
    slug = re.sub(r"[^a-z0-9]+", "_", base).strip("_")
    if not slug or slug.upper() == "INDEX":
        slug = "custom_flow"
    return f"{slug}.md"


class _ConfluenceHTMLConverter(HTMLParser):
    """Zero-dependency HTML -> clean SOP Markdown converter tailored for Confluence exports."""

    SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "noscript", "svg", "button"}
    BLOCK_TAGS = {"p", "div", "section", "article", "blockquote", "pre", "tr", "hr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str = ""
        self._head_title: str = ""
        self.lines: list[str] = []
        self._buf: list[str] = []
        self._skip_depth: int = 0
        self._in_title_tag: bool = False
        self._heading_level: int = 0
        self._list_depth: int = 0
        self._in_li: bool = False
        self._in_strong: bool = False
        self._in_code: bool = False
        self._in_table: bool = False
        self._table_rows: list[list[str]] = []
        self._current_row: list[str] | None = None
        self._cell_buf: list[str] = []
        self._in_cell: bool = False
        self._callout_prefix: str = ""

    def _flush_buf(self) -> None:
        text = re.sub(r"[ \t\r\n]+", " ", "".join(self._buf)).strip()
        self._buf.clear()
        if not text:
            return
        if self._heading_level:
            if self._heading_level == 1 and not self.title:
                self.title = text
            else:
                prefix = "##" if self._heading_level <= 2 else "###"
                self.lines.append(f"\n{prefix} {text}")
            return
        if self._in_li:
            indent = "  " * max(0, self._list_depth - 1)
            self.lines.append(f"{indent}- {text}")
            return
        if self._callout_prefix:
            self.lines.append(f"- **{self._callout_prefix}:** {text}")
            self._callout_prefix = ""
            return
        self.lines.append(text)

    def _flush_table(self) -> None:
        if not self._table_rows:
            return
        max_cols = max(len(r) for r in self._table_rows)
        if max_cols == 0:
            self._table_rows.clear()
            return
        norm = [r + [""] * (max_cols - len(r)) for r in self._table_rows]
        self.lines.append("")
        self.lines.append("| " + " | ".join(norm[0]) + " |")
        self.lines.append("| " + " | ".join(["---"] * max_cols) + " |")
        for row in norm[1:]:
            self.lines.append("| " + " | ".join(row) + " |")
        self.lines.append("")
        self._table_rows.clear()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        cls = attr_map.get("class", "").lower()
        el_id = attr_map.get("id", "").lower()

        if self._skip_depth > 0:
            if tag not in ("br", "hr", "img", "meta", "link", "input"):
                self._skip_depth += 1
            return

        # Skip Confluence navigation, breadcrumbs, metadata, sidebars, comments
        skip_markers = (
            "page-metadata", "breadcrumb", "ia-splitter-left", "footer", "comments-section",
            "likes-and-labels", "aui-header", "toc-macro", "confluence-navigation",
        )
        if tag in self.SKIP_TAGS or any(m in cls or m in el_id for m in skip_markers):
            if tag not in ("br", "hr", "img", "meta", "link", "input"):
                self._skip_depth = 1
            return

        if tag == "title":
            self._in_title_tag = True
            return

        # Confluence info / warning / tip panels
        if "confluence-information-macro-warning" in cls or "panel-warning" in cls:
            self._callout_prefix = "Warning"
        elif "confluence-information-macro-note" in cls or "confluence-information-macro-tip" in cls:
            self._callout_prefix = "Note"
        elif "confluence-information-macro" in cls:
            self._callout_prefix = "Info"

        if tag in ("h1", "h2", "h3", "h4"):
            self._flush_buf()
            self._heading_level = int(tag[1])
        elif tag in ("ul", "ol"):
            self._flush_buf()
            self._list_depth += 1
        elif tag == "li":
            self._flush_buf()
            self._in_li = True
        elif tag == "table":
            self._flush_buf()
            self._in_table = True
            self._table_rows = []
        elif tag == "tr" and self._in_table:
            self._current_row = []
        elif tag in ("td", "th") and self._in_table:
            self._in_cell = True
            self._cell_buf = []
        elif tag in ("strong", "b") and not self._in_cell and not self._heading_level:
            self._in_strong = True
            self._buf.append("**")
        elif tag == "code" and not self._in_cell:
            self._in_code = True
            self._buf.append("`")
        elif tag == "br":
            if self._in_cell:
                self._cell_buf.append(" ")
            else:
                self._flush_buf()
        elif tag == "p":
            if not self._in_cell:
                self._flush_buf()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if self._skip_depth > 0:
            if tag not in ("br", "hr", "img", "meta", "link", "input"):
                self._skip_depth -= 1
            return

        if tag == "title":
            self._in_title_tag = False
            return
        if tag in ("h1", "h2", "h3", "h4"):
            self._flush_buf()
            self._heading_level = 0
        elif tag in ("ul", "ol"):
            self._flush_buf()
            self._list_depth = max(0, self._list_depth - 1)
        elif tag == "li":
            self._flush_buf()
            self._in_li = False
        elif tag in ("td", "th") and self._in_cell:
            cell_txt = re.sub(r"\s+", " ", "".join(self._cell_buf)).strip().replace("|", "\\|")
            if self._current_row is not None:
                self._current_row.append(cell_txt)
            self._cell_buf.clear()
            self._in_cell = False
        elif tag == "tr" and self._in_table and self._current_row is not None:
            if any(c.strip() for c in self._current_row):
                self._table_rows.append(self._current_row)
            self._current_row = None
        elif tag == "table" and self._in_table:
            self._flush_table()
            self._in_table = False
        elif tag in ("strong", "b") and self._in_strong:
            self._buf.append("**")
            self._in_strong = False
        elif tag == "code" and self._in_code:
            self._buf.append("`")
            self._in_code = False
        elif tag in ("p", "div", "blockquote", "pre"):
            if not self._in_cell:
                self._flush_buf()

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._in_title_tag:
            cleaned = re.sub(r"\s+", " ", data).strip()
            if cleaned and not self._head_title:
                # Strip trailing " - Space Name - Confluence"
                self._head_title = re.split(r"\s+[-|]\s+(?:Confluence|Atlassian)", cleaned, maxsplit=1)[0].strip()
            return
        if self._in_cell:
            self._cell_buf.append(data)
        else:
            self._buf.append(data)

    def get_markdown(self, fallback_title: str = "Imported SOP") -> tuple[str, str]:
        self._flush_buf()
        self._flush_table()
        title = self.title.strip() or self._head_title.strip() or fallback_title
        body = "\n".join(self.lines)
        body = re.sub(r"\*\*\s*\*\*", "", body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        return title, body


def parse_html_to_sop(html_text: str, fallback_title: str = "Imported SOP") -> dict:
    # Handle Confluence Word (.doc) MIME/MHTML quoted-printable wrapper if present
    text = html_text
    if "Content-Transfer-Encoding: quoted-printable" in text[:2500] or "=3D" in text[:4000]:
        html_start = re.search(r"(?i)<(?:!doctype\s+html|html|body|div)\b", text)
        if html_start:
            text = text[html_start.start():]
        try:
            text = quopri.decodestring(text.encode("utf-8", errors="ignore")).decode("utf-8", errors="ignore")
        except Exception:
            pass
    # Strip trailing MIME boundary if present
    text = re.sub(r"\r?\n------=_Part_[\s\S]*$", "", text)

    parser = _ConfluenceHTMLConverter()
    parser.feed(text)
    parser.close()
    title, body = parser.get_markdown(fallback_title)
    if not body:
        # Plain text fallback
        plain = html_unescape(re.sub(r"<[^>]+>", "\n", text))
        body = re.sub(r"\n{3,}", "\n\n", plain).strip()
    if not re.search(r"(?m)^##\s+", body):
        body = f"## 1. {title}\n{body}"
    return {
        "title": title,
        "tag": "Imported",
        "fileName": slugify_filename(title or fallback_title),
        "content": f"# {title}\n\n{body}\n",
    }


def parse_docx_bytes(raw_bytes: bytes, fallback_title: str = "Imported SOP") -> dict:
    """Zero-dependency .docx parser using Python stdlib zipfile + ElementTree."""
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    body_el = root.find("w:body", ns)
    if body_el is None:
        raise ValueError("Invalid DOCX structure (missing word/document.xml body).")

    def extract_para_text(p_el: ET.Element) -> str:
        parts: list[str] = []
        for node in p_el.iter():
            tag = node.tag.split("}")[-1]
            if tag == "t" and node.text:
                parts.append(node.text)
            elif tag == "tab":
                parts.append(" ")
            elif tag == "br":
                parts.append("\n")
        return re.sub(r"[ \t]+", " ", "".join(parts)).strip()

    doc_title = ""
    lines: list[str] = []

    for child in body_el:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            txt = extract_para_text(child)
            if not txt:
                continue
            ppr = child.find("w:pPr", ns)
            style_val = ""
            is_list = False
            if ppr is not None:
                pstyle = ppr.find("w:pStyle", ns)
                if pstyle is not None:
                    style_val = (pstyle.attrib.get(f"{{{ns['w']}}}val") or "").lower()
                if ppr.find("w:numPr", ns) is not None:
                    is_list = True

            if style_val in ("title", "heading1", "heading 1") or re.match(r"^heading\s*1$", style_val):
                if not doc_title:
                    doc_title = txt
                else:
                    lines.append(f"\n## {txt}")
            elif style_val.startswith("heading") or "заголовок" in style_val:
                lvl = 2 if any(d in style_val for d in ("2", "1")) else 3
                lines.append(f"\n{'#' * lvl} {txt}")
            elif is_list:
                lines.append(f"- {txt}")
            else:
                lines.append(txt)
        elif tag == "tbl":
            rows: list[list[str]] = []
            for tr in child.findall("w:tr", ns):
                row_cells: list[str] = []
                for tc in tr.findall("w:tc", ns):
                    c_texts = [extract_para_text(p) for p in tc.findall("w:p", ns)]
                    cell = " ".join(t for t in c_texts if t).replace("|", "\\|").strip()
                    row_cells.append(cell)
                if any(row_cells):
                    rows.append(row_cells)
            if rows:
                max_c = max(len(r) for r in rows)
                norm = [r + [""] * (max_c - len(r)) for r in rows]
                lines.append("")
                lines.append("| " + " | ".join(norm[0]) + " |")
                lines.append("| " + " | ".join(["---"] * max_c) + " |")
                for r in norm[1:]:
                    lines.append("| " + " | ".join(r) + " |")
                lines.append("")

    title = doc_title or fallback_title
    md_body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if not re.search(r"(?m)^##\s+", md_body):
        md_body = f"## 1. {title}\n{md_body}"
    return {
        "title": title,
        "tag": "Imported",
        "fileName": slugify_filename(title or fallback_title),
        "content": f"# {title}\n\n{md_body}\n",
    }


def call_gemini_flow_helper(
    api_key: str,
    model: str,
    action: str,
    title: str,
    sections: list[dict],
) -> dict:
    """Translate SOP sections EN<->UA or structure raw pasted Confluence text into crisp SOP cards."""
    clean_model = model.strip() if MODEL_ID_RE.match(model.strip()) else "gemini-3.5-flash-lite"

    if action == "translate_uk":
        instruction = (
            "Translate this Customer Support SOP into natural, clear, accurate Ukrainian for support agents. "
            "Preserve all Markdown formatting (`- **...:**`, tables, numbers, SLAs, payment methods, and technical terms like ARN, KYC, 3DS, TxID, SEPA, Chargeback). "
            "Keep the exact same number of sections in the same order."
        )
    elif action == "translate_en":
        instruction = (
            "Translate this Customer Support SOP into natural, clear, concise professional English for support agents. "
            "Preserve all Markdown formatting (`- **...:**`, tables, numbers, SLAs, and technical terms). "
            "Keep the exact same number of sections in the same order."
        )
    else:
        instruction = (
            "Restructure and clean up this raw pasted Confluence / guideline content into crisp, scannable Customer Support SOP section cards. "
            "Keep the SAME language as the input text (do NOT translate unless mixed). "
            "Preserve EVERY factual rule, limit, fee, SLA, and escalation path without inventing anything. "
            "Format bullets cleanly (e.g., `- **Check:** ...`, `- **SLA:** ...`, `- **Escalation:** ...`)."
        )

    system_prompt = (
        f"{instruction}\n\n"
        "Return ONLY valid JSON (no markdown code fences) matching this exact schema:\n"
        "{\n"
        '  "title": "Clean SOP document title",\n'
        '  "sections": [\n'
        '    { "title": "Section heading", "body": "Clean markdown bullets/tables for this section" }\n'
        "  ]\n"
        "}\n"
    )

    input_payload = {"title": title, "sections": sections}
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": json.dumps(input_payload, ensure_ascii=False)}]}],
        "generationConfig": {
            "temperature": 0.2,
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
        with urllib.request.urlopen(req, timeout=50) as resp:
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
        raise RuntimeError("Gemini returned no candidates.")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S).strip()
    parsed = json.loads(text)
    if not isinstance(parsed.get("sections"), list):
        raise RuntimeError("Gemini returned unexpected JSON shape.")
    parsed["_model"] = clean_model
    return parsed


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

        if path == "/api/flow/import-file":
            raw_name = str(body.get("fileName", "imported_sop")).strip() or "imported_sop"
            ext = Path(raw_name).suffix.lower()
            fallback_title = re.sub(r"[_-]+", " ", Path(raw_name).stem).strip() or "Imported SOP"
            b64 = str(body.get("base64Data", "")).strip()
            raw_text = str(body.get("textData", ""))
            try:
                if ext == ".docx":
                    if not b64:
                        self._send_json({"error": "Missing .docx binary payload"}, HTTPStatus.BAD_REQUEST)
                        return
                    parsed_doc = parse_docx_bytes(base64.b64decode(b64), fallback_title=fallback_title)
                elif ext in (".html", ".htm", ".doc", ".mht", ".mhtml"):
                    if b64:
                        raw_html = base64.b64decode(b64).decode("utf-8", errors="ignore")
                    else:
                        raw_html = raw_text
                    parsed_doc = parse_html_to_sop(raw_html, fallback_title=fallback_title)
                else:
                    txt = base64.b64decode(b64).decode("utf-8", errors="ignore") if b64 else raw_text
                    parsed_doc = {
                        "title": fallback_title,
                        "tag": "Imported",
                        "fileName": slugify_filename(fallback_title),
                        "content": txt.strip() + "\n",
                    }
                self._send_json({"ok": True, **parsed_doc})
            except Exception as exc:
                self._send_json({"error": f"Import failed: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/gemini/flow-helper":
            action = str(body.get("action", "structure")).strip()
            title = str(body.get("title", "Support SOP")).strip()
            sections = body.get("sections") if isinstance(body.get("sections"), list) else []
            api_key = str(body.get("apiKey", "")).strip() or os.environ.get("GEMINI_API_KEY", "").strip()
            model = str(body.get("model", "gemini-3.5-flash-lite")).strip()
            if not sections:
                self._send_json({"error": "No SOP sections to process."}, HTTPStatus.BAD_REQUEST)
                return
            if not api_key:
                self._send_json(
                    {"error": "Missing Gemini API key. Paste your free key in AI Copilot settings or set GEMINI_API_KEY."},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            try:
                result = call_gemini_flow_helper(api_key, model, action, title, sections)
                self._send_json({"ok": True, "result": result})
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
            return

        if path == "/api/flow/save":
            title = str(body.get("title", "")).strip()
            tag = str(body.get("tag", "General")).strip() or "General"
            tag_uk = str(body.get("tagUk", "")).strip()
            content = str(body.get("content", "")).strip()
            req_name = str(body.get("fileName", "")).strip()
            uk_entries = body.get("ukEntries") if isinstance(body.get("ukEntries"), dict) else None
            uk_only = bool(body.get("ukOnly", False))

            if not content and not uk_only:
                self._send_json({"error": "Flow content cannot be empty"}, HTTPStatus.BAD_REQUEST)
                return

            file_name = slugify_filename(req_name or title or "custom_flow")
            target = resolve_flow_path(file_name)
            if not target:
                self._send_json({"error": "Invalid file name"}, HTTPStatus.BAD_REQUEST)
                return

            if not uk_only and content:
                formatted = format_flow_markdown(title or file_name[:-3].replace("_", " ").title(), tag, content)
                target.write_text(formatted, encoding="utf-8")

            if uk_entries or tag_uk:
                uk_pack = sync.load_uk_pack(sync.UK_PACK_FILE)
                if tag_uk and tag:
                    uk_pack.setdefault("flowTagsUk", {})[tag] = tag_uk
                if uk_entries:
                    flows_uk = uk_pack.setdefault("flowsUk", {})
                    for en_key, entry in uk_entries.items():
                        if not isinstance(entry, dict):
                            continue
                        t_uk = str(entry.get("titleUk", "")).strip()
                        b_uk = str(entry.get("bodyUk", "")).strip()
                        if en_key and (t_uk or b_uk):
                            flows_uk[str(en_key)] = {
                                "titleUk": t_uk or str(en_key),
                                "bodyUk": b_uk,
                            }
                sync.UK_PACK_FILE.write_text(
                    json.dumps(uk_pack, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )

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
