# AI Support Copilot Toolkit — Visual Studio + Offline Support Cockpit

A zero-dependency **Customer Support Operations Toolkit** built for everyday support agents (no coding, Markdown, or JSON knowledge required). Manage your SOPs, 3-click decision trees, and reply macros visually in your browser — and automatically compile everything into four synchronized outputs from a single source of truth.

## What's Inside

- **Visual Knowledge Base Studio (`start.bat` / `python app.py`)**
  - **Drag & Drop SOP Importer:** drop any `.txt` or `.md` guideline file straight into the browser (or paste plain text), pick a category tag, and save — automatically formats the file into `flows/`, updates `flows/INDEX.md`, and syncs everything.
  - **Visual Flow Wizard Builder:** add and edit 3-click decision trees (`Category → Scenario → Condition`, checklists, replies, escalation templates) using simple forms — zero raw JSON editing.
  - **Visual Macro & Hotkey Editor:** create reply templates with clickable variable chips (`{COIN}`, `{NETWORK}`, `{AMOUNT}`, `{TIME}`) and text-expander triggers (`;hi`, `;tx`, `;wait`).
  - **1-Click Exports:** download fresh AutoHotkey v2 (`.ahk`), Espanso (`.yml`), and LLM system prompt (`.txt`) files right from the UI.
- **Live-Shift Support Cockpit (`cockpit/index.html`)**
  - **3-Click Flow Wizard** with interactive checklists, SLA/fee badges, Standard + De-escalation replies, and 1-click Escalation Ticket pre-fill.
  - **Offline Message Parser:** paste a customer message to auto-extract TxID, wallet address, coin, network, and amount locally in the browser (no data leaves your PC).
  - **Multi-Chat Hold Timers** (`Chat 1`, `Chat 2`, `Chat 3`) with auto-start when copying Hold macros.
  - **Blockchain Explorer Launcher**, **Escalation Ticket Builder**, **Rollover/Wagering Calculator**, **UTC ↔ Local Time Converter**, **Restricted GEO Quick-Check**, Dark/Light themes, and **EN / UA** UI switcher.
- **4 Auto-Synced Outputs from One Source of Truth:**
  1. `cockpit/data.js` — Offline Web UI bundle
  2. `hotkeys/support_macros.ahk` — AutoHotkey v2 layout-safe clipboard-paste hotstrings
  3. `hotkeys/espanso_support.yml` — Cross-platform Espanso text-expander config
  4. `hotkeys/support_system_prompt.txt` — QA-grounded LLM system prompt (compatible with [ai-screen-copilot](https://github.com/qoogi/ai-screen-copilot))

## Architecture

```text
   Visual Studio UI (start.bat → http://127.0.0.1:8765)
            │  (Drag & drop .txt/.md, Visual Wizard & Macro forms)
            ▼
flows/*.md + flows/wizard.json + macros/tone_of_voice.md
            │
            ▼  auto-sync (scripts/sync.py)
   ┌────────┼────────────────┬──────────────────────────┐
   ▼        ▼                ▼                          ▼
cockpit/  support_macros  espanso_support.yml   support_system_prompt.txt
data.js   .ahk (AHK v2)   (Espanso YAML)        (LLM Grounding Prompt)
```

## Quick Start (Zero Dependencies — Python 3.10+ Only)

### Option 1 — Full Visual Studio Mode *(Recommended)*
- **Windows:** double-click **`start.bat`**
- **macOS / Linux:** run `python3 app.py` (or `./start.sh`)

Your browser opens automatically at `http://127.0.0.1:8765` with **Studio Live (Auto-Sync)** enabled. Open tab **✦ 6. Studio (Add / Edit)** to drag & drop guidelines, add macros, or customize the Flow Wizard visually.

### Option 2 — 100% Offline Static Mode *(No Python Required)*
Simply open `cockpit/index.html` directly in any modern browser. Everything works offline using `cockpit/data.js` + browser `localStorage`, and you can still download generated `.md`, `.json`, `.ahk`, `.yml`, and `.txt` exports right from the Studio tab.

## Included Demo Data

Ships with clean, company-agnostic demo SOPs (`deposits_withdrawals.md`, `kyc_compliance.md`, `escalations.md`), 10 starter macros, and a 3-category Flow Wizard so you can test the entire workflow immediately.

## License

MIT
