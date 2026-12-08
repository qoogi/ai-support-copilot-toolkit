#!/usr/bin/env python3
"""
AI Support Copilot Toolkit — Single Source of Truth Sync Engine
Reads:
  - macros/tone_of_voice.md
  - flows/*.md (excluding INDEX.md)
  - flows/wizard.json
Generates:
  - cockpit/data.js
  - hotkeys/support_macros.ahk          (AutoHotkey v2 — layout-safe clipboard paste)
  - hotkeys/espanso_support.yml         (Espanso match config)
  - hotkeys/support_system_prompt.txt   (LLM grounding prompt)
  - flows/INDEX.md                      (auto-updated map of all SOP files)
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOWS_DIR = ROOT / "flows"
INDEX_FILE = FLOWS_DIR / "INDEX.md"
MACROS_FILE = ROOT / "macros" / "tone_of_voice.md"
WIZARD_FILE = FLOWS_DIR / "wizard.json"
UK_PACK_FILE = FLOWS_DIR / "uk_pack.json"
COCKPIT_DATA_FILE = ROOT / "cockpit" / "data.js"
HOTKEYS_DIR = ROOT / "hotkeys"
AHK_FILE = HOTKEYS_DIR / "support_macros.ahk"
ESPANSO_FILE = HOTKEYS_DIR / "espanso_support.yml"
PROMPT_FILE = HOTKEYS_DIR / "support_system_prompt.txt"

FILE_TAG_MAP = {
    "general_account.md": "General & Account",
    "payments_fiat.md": "Payments & Banking",
    "kyc_compliance.md": "KYC & Compliance",
    "bonuses_vip.md": "Bonuses & VIP",
    "games_sportsbook.md": "Games & Sportsbook",
    "escalations.md": "Escalations",
    "crypto_optional.md": "Crypto (Add-on)",
    "billing_refunds.md": "Billing / Refunds",
    "technical_support.md": "Tech Support",
}


def parse_macros(md_path: Path) -> list[dict]:
    if not md_path.exists():
        return []
    lines = md_path.read_text(encoding="utf-8").splitlines()
    macros: list[dict] = []
    i = 0
    idx = 1

    header_re = re.compile(r"^###\s+(.+?)\s*$")
    meta_re = re.compile(r"\s*\[(.+?)\]\s*$")

    while i < len(lines):
        m = header_re.match(lines[i])
        if not m:
            i += 1
            continue

        raw_title = m.group(1).strip()
        cat = "General"
        key = ""

        meta_match = meta_re.search(raw_title)
        if meta_match:
            title = raw_title[: meta_match.start()].strip()
            meta_parts = [p.strip() for p in meta_match.group(1).split("|")]
            for part in meta_parts:
                if ":" in part:
                    k, v = part.split(":", 1)
                    k = k.strip().lower()
                    v = v.strip()
                    if k == "cat":
                        cat = v
                    elif k == "key":
                        key = v
        else:
            title = raw_title

        i += 1
        quote_lines: list[str] = []
        while i < len(lines):
            line = lines[i]
            if line.startswith(">"):
                quote_lines.append(re.sub(r"^>\s?", "", line))
                i += 1
            elif line.strip() == "" and not quote_lines:
                i += 1
            else:
                break

        text = "\n".join(quote_lines).strip()
        if text:
            macros.append(
                {
                    "id": f"sync_m{idx}",
                    "cat": cat,
                    "key": key,
                    "title": title,
                    "text": text,
                    "synced": True,
                }
            )
            idx += 1

    return macros


def save_macros_markdown(macros: list[dict], md_path: Path = MACROS_FILE) -> None:
    """Write macros back to macros/tone_of_voice.md while preserving the header & principles."""
    prefix = (
        "# Tone of Voice & Support Macros\n\n"
        "> **Auto-Sync Format:** Each macro uses `### Title [cat: Category | key: ;trigger]` "
        "followed by a `> ...` quote block.\n\n"
        "## Core Principles\n"
        "- **Clear, empathetic, concise Support English** — friendly and professional.\n"
        "- **Empathy first → clear action/explanation → concrete next step.**\n"
        "- **Never blame the customer** or disclose internal risk/compliance mechanisms.\n"
        "- **Never promise unverified SLAs** or guaranteed fund recovery.\n"
    )
    if md_path.exists():
        existing = md_path.read_text(encoding="utf-8")
        # Keep everything before the first `### ` macro heading
        m = re.search(r"(?m)^###\s+", existing)
        if m:
            prefix = existing[: m.start()].rstrip() + "\n"

    blocks = [prefix.rstrip(), ""]
    for item in macros:
        title = str(item.get("title", "Untitled")).strip()
        cat = str(item.get("cat", "General")).strip() or "General"
        key = str(item.get("key", "")).strip()
        text = str(item.get("text", "")).strip()
        if not text:
            continue
        meta = f"cat: {cat} | key: {key}" if key else f"cat: {cat}"
        blocks.append(f"### {title} [{meta}]")
        for line in text.splitlines():
            blocks.append(f"> {line}" if line.strip() else ">")
        blocks.append("")

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(blocks).rstrip() + "\n", encoding="utf-8")


def clean_markdown_body(raw: str) -> str:
    """Keep text crisp and readable inside Cockpit flow cards."""
    text = raw.strip()
    text = re.sub(r"^---+\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def derive_tag_for_file(md_path: Path, content: str) -> str:
    # Support optional metadata line: <!-- tag: Payments -->
    tag_match = re.search(r"<!--\s*tag:\s*(.+?)\s*-->", content)
    if tag_match:
        return tag_match.group(1).strip()
    return FILE_TAG_MAP.get(md_path.name, md_path.stem.replace("_", " ").title())


def parse_flows(flows_dir: Path) -> list[dict]:
    flows: list[dict] = []
    idx = 1

    md_files = sorted(p for p in flows_dir.glob("*.md") if p.name.upper() != "INDEX.MD")

    for md_path in md_files:
        content = md_path.read_text(encoding="utf-8")
        tag = derive_tag_for_file(md_path, content)
        # Strip metadata comment from visible body
        visible_content = re.sub(r"<!--\s*tag:.*?-->\s*", "", content)

        h1_match = re.search(r"^#\s+(.+)$", visible_content, flags=re.MULTILINE)
        doc_title = h1_match.group(1).strip() if h1_match else md_path.stem.replace("_", " ").title()

        sections = re.split(r"(?m)^##\s+", visible_content)
        if len(sections) <= 1:
            body = clean_markdown_body(
                re.sub(r"^#\s+.+$", "", visible_content, count=1, flags=re.MULTILINE)
            )
            if body:
                flows.append(
                    {
                        "id": f"sync_f{idx}",
                        "tag": tag,
                        "source": f"flows/{md_path.name}",
                        "fileName": md_path.name,
                        "title": doc_title,
                        "body": body,
                        "synced": True,
                    }
                )
                idx += 1
            continue

        for sec in sections[1:]:
            sec_lines = sec.splitlines()
            if not sec_lines:
                continue
            sec_title = sec_lines[0].strip()
            sec_body = clean_markdown_body("\n".join(sec_lines[1:]))
            if not sec_body:
                continue
            flows.append(
                {
                    "id": f"sync_f{idx}",
                    "tag": tag,
                    "source": f"flows/{md_path.name}",
                    "fileName": md_path.name,
                    "title": sec_title,
                    "body": sec_body,
                    "synced": True,
                }
            )
            idx += 1

    return flows


def list_flow_files(flows_dir: Path = FLOWS_DIR) -> list[dict]:
    """Return raw Markdown files for Studio Mode visual editor."""
    items: list[dict] = []
    for md_path in sorted(p for p in flows_dir.glob("*.md") if p.name.upper() != "INDEX.MD"):
        raw = md_path.read_text(encoding="utf-8")
        tag = derive_tag_for_file(md_path, raw)
        h1 = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
        title = h1.group(1).strip() if h1 else md_path.stem.replace("_", " ").title()
        sections = re.findall(r"(?m)^##\s+(.+)$", raw)
        items.append(
            {
                "fileName": md_path.name,
                "title": title,
                "tag": tag,
                "sections": sections,
                "content": raw,
            }
        )
    return items


def rebuild_index_md(flows_dir: Path = FLOWS_DIR) -> None:
    """Keep flows/INDEX.md automatically synchronized with all SOP files."""
    rows = [
        "# Knowledge Base Map (INDEX)",
        "",
        "> Single Source of Truth for the AI Support Copilot. Edit visually via **Studio Mode (`start.bat`)** or edit files directly and run `python scripts/sync.py` (`sync.bat`).",
        "",
        "| File | Category | Sections / Topics |",
        "|---|---|---|",
    ]
    for item in list_flow_files(flows_dir):
        topics = ", ".join(item["sections"][:6]) if item["sections"] else item["title"]
        rows.append(f"| `flows/{item['fileName']}` | {item['tag']} | {topics} |")

    rows.append("| `flows/wizard.json` | Flow Wizard | Interactive 3-click Decision Trees (checklists, scripts, escalations) |")
    rows.append("| `macros/tone_of_voice.md` | Macros & Tone | Brand tone of voice + AutoHotkey/Espanso text-expander triggers |")
    INDEX_FILE.write_text("\n".join(rows) + "\n", encoding="utf-8")


def load_uk_pack(pack_path: Path = UK_PACK_FILE) -> dict:
    if not pack_path.exists():
        return {"macroCatsUk": {}, "flowTagsUk": {}, "macrosUk": {}, "flowsUk": {}}
    try:
        return json.loads(pack_path.read_text(encoding="utf-8"))
    except Exception:
        return {"macroCatsUk": {}, "flowTagsUk": {}, "macrosUk": {}, "flowsUk": {}}


def apply_uk_pack(macros: list[dict], flows: list[dict], uk_pack: dict) -> None:
    macro_cats_uk = uk_pack.get("macroCatsUk", {})
    macros_uk = uk_pack.get("macrosUk", {})
    flow_tags_uk = uk_pack.get("flowTagsUk", {})
    flows_uk = uk_pack.get("flowsUk", {})

    for m in macros:
        m["catUk"] = macro_cats_uk.get(m.get("cat", ""), m.get("cat", ""))
        tr = macros_uk.get(m.get("key", ""))
        if tr:
            m["titleUk"] = tr.get("titleUk", m["title"])
            m["textUk"] = tr.get("textUk", m["text"])

    for f in flows:
        f["tagUk"] = flow_tags_uk.get(f.get("tag", ""), f.get("tag", ""))
        tr = flows_uk.get(f.get("title", ""))
        if tr:
            f["titleUk"] = tr.get("titleUk", f["title"])
            f["bodyUk"] = clean_markdown_body(tr.get("bodyUk", f["body"]))


def load_wizard(wizard_path: Path) -> dict:
    if not wizard_path.exists():
        return {"version": "2.0", "categories": []}
    return json.loads(wizard_path.read_text(encoding="utf-8"))


def write_cockpit_data(synced_at: str, macros: list[dict], flows: list[dict], wizard: dict, uk_pack: dict | None = None) -> None:
    payload = {
        "syncedAt": synced_at,
        "macros": macros,
        "flows": flows,
        "wizard": wizard,
        "ukPack": uk_pack or {},
    }
    js = (
        "// AUTO-GENERATED by scripts/sync.py — do not edit manually.\n"
        "// Edit visually via start.bat (Studio Mode) or edit flows/*.md and run sync.bat.\n"
        f"window.COPILOT_DATA = {json.dumps(payload, ensure_ascii=False, indent=2)};\n"
    )
    COCKPIT_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    COCKPIT_DATA_FILE.write_text(js, encoding="utf-8")


def ahk_escape(text: str) -> str:
    return (
        text.replace("`", "``")
        .replace('"', '`"')
        .replace("\r\n", "`n")
        .replace("\n", "`n")
    )


def write_ahk(synced_at: str, macros: list[dict]) -> int:
    HOTKEYS_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        "; =====================================================================",
        "; AI Support Copilot — Text Expander (AutoHotkey v2)",
        f"; Auto-generated: {synced_at} via scripts/sync.py",
        "; Usage: type trigger (e.g. ;hi) + Space/Enter in any chat tool.",
        "; Uses clipboard paste so it works cleanly across all keyboard layouts.",
        "; Hotkey: Ctrl+Alt+R reloads this script.",
        "; =====================================================================",
        "#Requires AutoHotkey v2.0",
        "#SingleInstance Force",
        "",
        "^!r::Reload",
        "",
        "PasteMacro(txt) {",
        "    saved := ClipboardAll()",
        '    A_Clipboard := ""',
        "    A_Clipboard := txt",
        "    if ClipWait(1) {",
        '        Send "^v"',
        "        Sleep 120",
        "    }",
        "    A_Clipboard := saved",
        "}",
        "",
    ]

    count = 0
    for m in macros:
        trigger = m.get("key", "").strip()
        if not trigger:
            continue
        title = m["title"]
        escaped = ahk_escape(m["text"])
        lines.append(f"; {title} [{m['cat']}]")
        lines.append(f":O:{trigger}:: {{")
        lines.append(f'    PasteMacro("{escaped}")')
        lines.append("}")
        lines.append("")
        count += 1

    AHK_FILE.write_text("\n".join(lines), encoding="utf-8")
    return count


def yaml_escape_double_quoted(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def write_espanso(synced_at: str, macros: list[dict]) -> int:
    HOTKEYS_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        "# AI Support Copilot — Text Expander (Espanso)",
        f"# Auto-generated: {synced_at} via scripts/sync.py",
        "# Copy to %APPDATA%\\espanso\\match\\support_copilot.yml",
        "",
        "matches:",
    ]

    count = 0
    for m in macros:
        trigger = m.get("key", "").strip()
        if not trigger:
            continue
        lines.append(f"  # {m['title']} [{m['cat']}]")
        lines.append(f'  - trigger: "{yaml_escape_double_quoted(trigger)}"')
        lines.append(f'    replace: "{yaml_escape_double_quoted(m["text"])}"')
        lines.append("")
        count += 1

    ESPANSO_FILE.write_text("\n".join(lines), encoding="utf-8")
    return count


def write_system_prompt(synced_at: str) -> int:
    HOTKEYS_DIR.mkdir(parents=True, exist_ok=True)
    header = f"""You are a fast, QA-grade AI Customer Support Copilot (synced: {synced_at}).

STRICT OPERATING & QA RULES:
1. Answer ONLY using the Support Knowledge Base below. NEVER invent internal limits, recovery fees, SLAs, or department names not written below.
2. If a specific internal rule or number is missing from the Knowledge Base, explicitly flag it in the Action Checklist so the agent verifies it internally before replying.
3. Never promise outcomes you cannot guarantee (fund recovery, instant payouts, KYC approval, or fee refunds). Never disclose internal anti-fraud, risk, or compliance triggers.
4. Escalation accuracy: Mark "Escalation: No" when the case is resolved on L1 by documented rules. Mark "Escalation: Yes (Department)" only when L2 action is genuinely required.
5. Tone, completeness & precision: Natural, warm, concise Support English. Answer EVERY sub-question the customer asks. State exact calculated numbers when known. Only mention "processing queue" for actual pending transfers/reviews.
6. Multi-turn continuity: If conversation history is present (Turn 2+), NEVER start with "Hello!" or repeat greetings — continue naturally.
7. Hold firm under pressure: If a customer argues against a verified rule in the Knowledge Base, stay empathetic and polite, hold firm, and clearly explain the exact rule logic without caving in or promising unjustified escalations.
8. Always format your response cleanly in this exact structure:

### Action Checklist
- 2–4 concise bullets: what to check in Admin & which exact SOP rule applies.
- **Escalation:** No / Yes (Department & required fields).

### Option 1 — Standard Reply
```text
<Clean, polite, concise ready-to-send Support English reply — plain text, no markdown>
```

### Option 2 — De-escalation Reply
```text
<Warmer, empathetic reply for frustrated/upset customers — plain text, no markdown>
```

---
# SUPPORT KNOWLEDGE BASE
"""
    parts = [header]

    if MACROS_FILE.exists():
        parts.append("\n## SOURCE: macros/tone_of_voice.md\n" + MACROS_FILE.read_text(encoding="utf-8").strip())

    for md_path in sorted(p for p in FLOWS_DIR.glob("*.md") if p.name.upper() != "INDEX.MD"):
        parts.append(f"\n## SOURCE: flows/{md_path.name}\n" + md_path.read_text(encoding="utf-8").strip())

    full_text = "\n\n".join(parts).strip() + "\n"
    PROMPT_FILE.write_text(full_text, encoding="utf-8")
    return len(full_text)


def run_sync() -> dict:
    synced_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rebuild_index_md(FLOWS_DIR)
    uk_pack = load_uk_pack(UK_PACK_FILE)
    macros = parse_macros(MACROS_FILE)
    flows = parse_flows(FLOWS_DIR)
    apply_uk_pack(macros, flows, uk_pack)
    wizard = load_wizard(WIZARD_FILE)

    write_cockpit_data(synced_at, macros, flows, wizard, uk_pack)
    ahk_count = write_ahk(synced_at, macros)
    espanso_count = write_espanso(synced_at, macros)
    prompt_chars = write_system_prompt(synced_at)

    return {
        "syncedAt": synced_at,
        "macrosCount": len(macros),
        "flowsCount": len(flows),
        "wizardCategories": len(wizard.get("categories", [])),
        "ahkCount": ahk_count,
        "espansoCount": espanso_count,
        "promptChars": prompt_chars,
    }


def main() -> None:
    stats = run_sync()
    print(f"[OK] Synced at {stats['syncedAt']}")
    print(
        f"  -> {COCKPIT_DATA_FILE.relative_to(ROOT)} "
        f"({stats['macrosCount']} macros, {stats['flowsCount']} flow cards, {stats['wizardCategories']} wizard categories)"
    )
    print(f"  -> {AHK_FILE.relative_to(ROOT)} ({stats['ahkCount']} hotstrings)")
    print(f"  -> {ESPANSO_FILE.relative_to(ROOT)} ({stats['espansoCount']} triggers)")
    print(f"  -> {PROMPT_FILE.relative_to(ROOT)} ({stats['promptChars']:,} chars)")


if __name__ == "__main__":
    main()
