# AI Support Copilot Toolkit (Single-Source-of-Truth Sync Engine + Offline Cockpit)

An end-to-end **AI Customer Support Operations** toolkit that compiles plain-Markdown SOPs, decision trees, and tone-of-voice macros into four synchronized outputs from a single command:

1. **Offline Support Cockpit & 3-Click Flow Wizard (`cockpit/index.html` + `cockpit/data.js`)** — zero-dependency browser workspace with instant search, checklists, escalation templates, and copy-ready replies.
2. **LLM System Prompt Bundle (`hotkeys/support_system_prompt.txt`)** — hot-reloaded knowledge base prompt designed to ground AI assistants (such as [ai-screen-copilot](../ai-screen-copilot)) with strict zero-hallucination guardrails.
3. **AutoHotkey v2 Text Expander (`hotkeys/support_macros.ahk`)** — layout-safe clipboard-paste hotstrings for Windows.
4. **Espanso Match Config (`hotkeys/espanso_support.yml`)** — cross-platform text expansion config.

## Architecture

```text
flows/*.md + flows/wizard.json + macros/tone_of_voice.md
                        │
                        ▼  python scripts/sync.py
   ┌────────────────────┼────────────────────┬─────────────────────────┐
   ▼                    ▼                    ▼                         ▼
cockpit/data.js   support_macros.ahk   espanso_support.yml   support_system_prompt.txt
(Offline Web UI)  (AutoHotkey v2)      (Espanso YAML)        (LLM Grounding Prompt)
```

## Quick Start

1. Edit or add Markdown SOPs in `flows/`, decision trees in `flows/wizard.json`, or macros in `macros/tone_of_voice.md`.
2. Run the sync engine:
   ```powershell
   python scripts/sync.py
   ```
   *(Or double-click `sync.bat` on Windows.)*
3. Open `cockpit/index.html` directly in any browser (works 100% offline).

## Included Demo Data

This repository ships with anonymized demo SOPs for a generic crypto/fintech support team (`deposits_withdrawals.md`, `kyc_compliance.md`, `escalations.md`) so you can test the full sync pipeline and Cockpit UI immediately.

## License

MIT
