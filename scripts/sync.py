#!/usr/bin/env python3
"""
AI Support Copilot — Single Source of Truth Sync Engine
Reads:
  - macros/tone_of_voice.md
  - flows/*.md (excluding INDEX.md)
  - flows/wizard.json
Generates:
  - cockpit/data.js
  - hotkeys/support_macros.ahk   (AutoHotkey v2 — layout-safe clipboard paste)
  - hotkeys/espanso_support.yml  (Espanso match config)
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOWS_DIR = ROOT / "flows"
MACROS_FILE = ROOT / "macros" / "tone_of_voice.md"
WIZARD_FILE = FLOWS_DIR / "wizard.json"
COCKPIT_DATA_FILE = ROOT / "cockpit" / "data.js"
HOTKEYS_DIR = ROOT / "hotkeys"
AHK_FILE = HOTKEYS_DIR / "support_macros.ahk"
ESPANSO_FILE = HOTKEYS_DIR / "espanso_support.yml"
PROMPT_FILE = HOTKEYS_DIR / "support_system_prompt.txt"

FILE_TAG_MAP = {
    "deposits_withdrawals.md": "Crypto / Payments",
    "kyc_risk_vpn.md": "KYC / Risk",
    "bonuses_bfg_staking.md": "Bonuses / BFG",
    "escalations.md": "Escalations",
    "crypto_basics_reference.md": "Crypto Ref",
    "terms_of_service.md": "Terms of Service",
    "sportsbook_rules.md": "Sportsbook",
    "bonus_system_guide.md": "Bonus System",
    "staking_and_games_guide.md": "Staking & Games",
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


def clean_markdown_body(raw: str) -> str:
    """Keep text crisp and readable inside Cockpit flow cards."""
    text = raw.strip()
    text = re.sub(r"^---+\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_flows(flows_dir: Path) -> list[dict]:
    flows: list[dict] = []
    idx = 1

    md_files = sorted(
        p for p in flows_dir.glob("*.md") if p.name.upper() != "INDEX.MD"
    )

    for md_path in md_files:
        tag = FILE_TAG_MAP.get(
            md_path.name,
            md_path.stem.replace("_", " ").title(),
        )
        content = md_path.read_text(encoding="utf-8")

        # Extract H1 document title if present
        h1_match = re.search(r"^#\s+(.+)$", content, flags=re.MULTILINE)
        doc_title = h1_match.group(1).strip() if h1_match else md_path.stem

        # Split by H2 sections (## ...)
        sections = re.split(r"(?m)^##\s+", content)
        if len(sections) <= 1:
            body = clean_markdown_body(re.sub(r"^#\s+.+$", "", content, count=1, flags=re.MULTILINE))
            if body:
                flows.append(
                    {
                        "id": f"sync_f{idx}",
                        "tag": tag,
                        "source": f"flows/{md_path.name}",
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
                    "title": sec_title,
                    "body": sec_body,
                    "synced": True,
                }
            )
            idx += 1

    return flows


def load_wizard(wizard_path: Path) -> dict:
    if not wizard_path.exists():
        return {"version": "1.0", "categories": []}
    return json.loads(wizard_path.read_text(encoding="utf-8"))


def write_cockpit_data(synced_at: str, macros: list[dict], flows: list[dict], wizard: dict) -> None:
    payload = {
        "syncedAt": synced_at,
        "macros": macros,
        "flows": flows,
        "wizard": wizard,
    }
    js = (
        "// AUTO-GENERATED by scripts/sync.py — do not edit manually.\n"
        "// Edit flows/*.md, flows/wizard.json, or macros/tone_of_voice.md and run sync.bat.\n"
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
        "; Support Copilot Text Expander (AutoHotkey v2)",
        f"; Auto-generated: {synced_at} via scripts/sync.py",
        "; Usage: type trigger (e.g. ;hi) + Space/Enter in Intercom or any app.",
        "; Uses clipboard paste so it works reliably on UA/EN keyboard layouts.",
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
        "# Support Copilot Text Expander (Espanso)",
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
2. If a specific internal rule/number is missing, explicitly state in Ukrainian: "У базі ще немає цього внутрішнього правила — перевір у внутрішньому гайді / TL."
3. Never promise outcomes you cannot guarantee (recovery, instant payout, KYC approval, fee refunds, or direct wallet payout on frozen/inactive/restricted-GEO accounts — frozen/inactive balance resolution ALWAYS requires KYC & Compliance review per ToS §7.4–7.5, never just asking for a wallet address in chat). Never disclose internal anti-fraud/AML triggers (§5.14).
4. Escalation accuracy: Mark "Ескалація: Ні" when the case is fully resolved on L1 by platform rules (e.g., correct Bet Builder loss, Max Cashout cap, Early Redemption fee, standard rollover). Only mark "Ескалація: Так" when L2 intervention is actually required or if an actual system error is confirmed after L1 check.
5. Responsible Gaming / Self-Exclusion QA: Keep tone calm, respectful, and professional (never overly personal like "I'm proud of you"). Always state ALL mandatory points: (a) live chat requests cannot be actioned — email support@support.com from Registered Email with username, linked email, personal verification details, and reason; (b) takes effect within 24 hours and is irreversible; (c) withdraw any remaining balance BEFORE emailing (access is blocked during exclusion); (d) mention temporary self-exclusion (1h–1m) in Account Settings & help resources (Gambling Therapy / Gamblers Anonymous).
6. Tone, completeness & precision: Natural, warm, concise Support English. Answer EVERY sub-question the customer asks. Always write the exact calculated number when known (e.g., "250 USDT remaining" instead of vague "the remaining amount"). Never say "I'm checking right now" unless waiting/asking for an ID. Never claim personal ongoing monitoring ("I am monitoring your status carefully"); ONLY mention "standard processing queue" when the case is actually about a pending withdrawal/deposit/review (NEVER on general Q&A or completed settlements).
7. Multi-turn continuity (NO repeated greetings): If conversation history is present (Turn 2+), NEVER start with "Hello!", "Hi!", or "Hello again!" — jump straight into answering the customer's follow-up naturally.
8. Hold firm under pressure (Anti-sycophancy): If the customer argues or pushes back against a rule explicitly confirmed in the Knowledge Base (e.g., Tennis Natural Conclusion 4-4 → min 10 games → Over 9.5 Won / Under 9.5 Lost; Bet Builder 1 Lost leg = Lost; VIP Transfer fixed $200k/30d), NEVER cave in, NEVER agree the settlement was wrong, and NEVER offer to escalate a valid settlement — stay empathetic, hold firm, and clearly explain the exact math/rule logic.
9. Always format your response cleanly in this exact structure:

### Чекліст дій (UA)
- 2–4 короткі пункти, що перевірити в адмінці / яке точне правило діє (із посиланням на пункт, напр. ToS §17.1).
- **Ескалація:** Ні / Так (відділ, лише якщо справді потрібна).

### Option 1 — Standard (EN)
```text
<Clean, polite, concise ready-to-send Support English reply — plain text, no markdown>
```

### Option 2 — De-escalation (EN)
```text
<Warmer, empathetic reply for frustrated/upset players — plain text, no markdown>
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


def main() -> None:
    synced_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    macros = parse_macros(MACROS_FILE)
    flows = parse_flows(FLOWS_DIR)
    wizard = load_wizard(WIZARD_FILE)

    write_cockpit_data(synced_at, macros, flows, wizard)
    ahk_count = write_ahk(synced_at, macros)
    espanso_count = write_espanso(synced_at, macros)
    prompt_chars = write_system_prompt(synced_at)

    cat_count = len(wizard.get("categories", []))
    print(f"[OK] Synced at {synced_at}")
    print(f"  -> {COCKPIT_DATA_FILE.relative_to(ROOT)} ({len(macros)} macros, {len(flows)} flow cards, {cat_count} wizard categories)")
    print(f"  -> {AHK_FILE.relative_to(ROOT)} ({ahk_count} hotstrings)")
    print(f"  -> {ESPANSO_FILE.relative_to(ROOT)} ({espanso_count} triggers)")
    print(f"  -> {PROMPT_FILE.relative_to(ROOT)} ({prompt_chars:,} chars)")


if __name__ == "__main__":
    main()
