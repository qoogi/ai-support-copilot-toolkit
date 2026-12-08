# AI Support Copilot Toolkit — Visual Studio + Offline Support Cockpit

> 🌐 **Language:** **English** | [🇺🇦 Українська](README.uk.md)

A zero-dependency **Customer Support Operations Toolkit** built for everyday online casino & iGaming support agents (no coding, Markdown, or JSON knowledge required). Manage SOPs, 3-click decision trees, and reply macros visually in your browser — and automatically compile everything into four synchronized outputs from a single source of truth.

> **Classic Online Casino First + Optional Crypto Add-on:** Focused out of the box on mainstream online casino support (Cards, E-Wallets, SEPA/Bank Transfers, KYC/SoF, Bonuses, Live Casino, Sportsbook, Responsible Gaming, and General Account flows), with a **1-click `₿ Crypto: ON / OFF` toggle** in the header for teams that also support crypto payments.

## Screenshots

### 1. Flow Wizard — 3-Click Decision Tree (Dark Mode, EN)
![Flow Wizard — 3-Click Decision Tree](docs/screenshots/01_flow_wizard_dark.png)

### 2. Visual Knowledge Base Studio — Drag & Drop SOP Editor (No Code Needed)
![Visual Knowledge Base Studio](docs/screenshots/02_visual_studio_dark.png)

### 3. AI Copilot (Gemini API) + Full Ukrainian Localization & Light Theme
![AI Copilot (Gemini) and Ukrainian Localization](docs/screenshots/03_tools_ua_light.png)

## What's Inside

- **Visual Knowledge Base Studio (`start.bat` / `python app.py`)**
  - **Confluence Copy-Paste & File Importer (`.html`, `.docx`, `.doc`, `.md`, `.txt`):** copy any **Confluence** (or Notion / Word) page with `Ctrl+C` and paste (`Ctrl+V`) straight into the Studio — or drop an exported Confluence **HTML / Word (`.docx` / `.doc`)** file. Headings, bullet lists, Markdown tables, and Confluence Info/Warning callout panels automatically convert into editable Visual Section Block cards (with optional *Append to current SOP* mode and automatic Cyrillic→Latin filename transliteration).
  - **Bilingual `🇬🇧 EN | 🇺🇦 UA` SOP Editor + 1-Click AI Translate / Structure:** edit existing SOP flows directly in **Ukrainian** (persisted cleanly into `flows/uk_pack.json`) or write brand-new SOPs natively in Ukrainian — zero English required! Includes 1-click **`✨ AI Structure`** (cleans raw pasted Confluence dumps into structured SOP cards) and **`🌐 AI Translate (EN↔UA)`** powered by Gemini.
  - **Visual Flow Wizard Builder:** add, rename, duplicate, reorder (`↑ / ↓`), and translate 3-click decision trees (`Category → Scenario → Condition`, checklists, replies, escalation templates) using simple forms — zero raw JSON editing.
  - **Visual Macro & Hotkey Editor:** create reply templates with clickable variable chips (`{METHOD}`, `{AMOUNT}`, `{CURRENCY}`, `{TIME}`, plus `{COIN}` / `{NETWORK}` in Crypto mode) and text-expander triggers (`;hi`, `;wait`, `;arn`, `;kyc`, `;selfex`, etc.).
  - **1-Click Exports:** download fresh AutoHotkey v2 (`.ahk`), Espanso (`.yml`), and LLM system prompt (`.txt`) files right from the UI.
- **Live-Shift Support Cockpit (`cockpit/index.html`)**
  - **✨ Built-in Multi-Chat AI Copilot (Gemini Vision + Agent Notes + Local Extractor):** manage up to **3 parallel customer chats (`Chat 1 / 2 / 3`)** with real multi-turn conversation memory. Includes a dedicated **Agent Notes / Admin Findings** field (explain what you verified in Admin), **`Ctrl+V` / Drag & Drop / File Upload Screenshot support** (Gemini Vision reads player receipts & errors!), a clean model dropdown defaulting to **`gemini-3.5-flash-lite`** (with live API model refresh & custom ID option), **local PII masking**, and instant offline extraction when no key is set.
  - **🎫 Jira-Ready Escalation Ticket Builder:** outputs ready-to-paste **Jira Wiki Markup** (tables, `h3.` headings, `{code}` blocks), **Markdown**, or **Plain Text**, with a dedicated 1-line **Jira Summary** (`Copy Summary`), **Copy Description**, smooth auto-scroll from Flow Wizard / AI Copilot, and optional **`↗ Open in Jira`** pre-filled issue launcher.
  - **Expanded 3-Click Flow Wizard + Quick Jump Search** across 47 scenarios with interactive checklists, SLA/fee badges, Standard + De-escalation replies, and 1-click Escalation Ticket pre-fill.
  - **100% Bilingual Content (`EN / UA`) + Independent Reply Language Toggle (`Reply: EN | UA`):** switch not just the UI, but **all 47 Flow Wizard trees, all 39 macros, and all 39 Knowledge Base cards** between English and Ukrainian — or read checklists in Ukrainian while copying ready replies in English (or vice versa).
  - **Live Tandem with [ai-screen-copilot](https://github.com/qoogi/ai-screen-copilot):** exposes `GET /api/prompt` (so the desktop HUD auto-syncs your latest SOPs live with zero file copying) and `POST /api/handoff` (so 1 click in the desktop HUD sends escalation data directly into the Cockpit Jira Builder!).
  - **Optional `₿ Crypto` Module Toggle:** keep the workspace clean for classic fiat casinos, or toggle `₿ Crypto: ON` anytime to reveal Crypto flows, Crypto macros, and the Blockchain Explorer Launcher.
  - **Multi-Chat Hold Timers** (`Chat 1`, `Chat 2`, `Chat 3`) with auto-start when copying Hold macros, **Rollover/Wagering & Bonus Max Cashout Calculators**, **UTC ↔ Local Time Converter**, **Restricted GEO Quick-Check (EN + UA)**, and Dark/Light themes.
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

Your browser opens automatically at `http://127.0.0.1:8765` with **Studio Live** enabled. Open **✦ Studio (Edit)** to drag & drop guidelines, add macros, or customize the Flow Wizard visually.

### Option 2 — 100% Offline Static Mode *(No Python Required)*
Simply open `cockpit/index.html` directly in any modern browser. Everything works offline using `cockpit/data.js` + browser `localStorage`, and you can still download generated `.md`, `.json`, `.ahk`, `.yml`, and `.txt` exports right from the Studio tab.

## Included Industry-Standard Demo Kit (Online Casino + Optional Crypto)

Ships with a ready-to-use, 100% company-agnostic Online Casino starter kit so you can test or adapt the entire workflow immediately:

- **7 SOP Knowledge Base Files (`flows/*.md`):**
  - `general_account.md` — Login/password resets, SMS/email OTP issues, profile detail changes, cache/app troubleshooting, duplicate accounts, standard closure vs RG, 3-strike abusive player protocol
  - `payments_fiat.md` — Card declines (3DS/MCC 7995), Pending Authorization drops, missing E-Wallet deposits (Skrill/Neteller/PayPal), SEPA/Bank transfers, withdrawal phases & ARN tracking, Closed-Loop policy, AML rollover (1x–3x), chargebacks
  - `kyc_compliance.md` — Standard KYC (ID + PoA + Masked Card/Wallet), rejection reasons, Source of Funds (SoF/EDD), Risk Hold non-disclosure, restricted GEO/VPN, lost 2FA & hacked accounts, Responsible Gaming / Permanent Self-Exclusion
  - `bonuses_vip.md` — Missing Welcome/Deposit bonuses (opt-in, excluded e-wallets), wagering & Max Bet, Max Cashout caps, Free Spins, Cashback/VIP, No manual L1 goodwill bonuses
  - `games_sportsbook.md` — Stuck slot rounds, Live Casino disconnects & dealer error reviews, RTP/RNG fairness de-escalation, Sportsbook settlement rules (90 min vs OT, Bet Builder, Cash Out, 48h postponed, Tennis walkover/retirement, Free Bets)
  - `escalations.md` — 7-department L2 escalation matrix, Formal Complaints / external ADR & GDPR procedures, structured ticket template
  - `crypto_optional.md` *(Optional Add-on)* — Crypto deposits, wrong network, missing Memo/Tag, below minimum, crypto withdrawals, and network reference
- **Expanded Flow Wizard (`flows/wizard.json`):** 8 categories (7 Classic Online Casino + 1 Optional Crypto), 18 scenarios, 47 interactive conditions with Quick Jump search, checklists, SLA/fee badges, Standard + De-escalation replies, and 1-click Escalation Ticket pre-fill.
- **39 Text-Expander Macros (`macros/tone_of_voice.md`):** organized across 9 categories (`;hi`, `;wait`, `;pass`, `;tech`, `;carddec`, `;preauth`, `;ewallet`, `;sepa`, `;wdrev`, `;wdsent`, `;arn`, `;closedloop`, `;rollover`, `;kyc`, `;sof`, `;risk`, `;rg`, `;selfex`, `;bonusmiss`, `;wager`, `;slot`, `;live`, `;rng`, `;adr`, `;abuse`, plus optional `;tx`, `;deppend`, `;wrongnet`, `;belowmin`).
- **100% Bilingual Content (`EN / UA`):** full Ukrainian & English translations for the entire UI, all 47 Flow Wizard decision trees (categories, scenarios, conditions, checklists, and both reply variants), all 39 macros, and all 39 Knowledge Base SOP cards (`flows/uk_pack.json`).
- **Optional Gemini API Grounding:** zero-dependency `POST /api/gemini` endpoint in `app.py` (plus direct browser mode offline) using your own free [Google AI Studio](https://aistudio.google.com/apikey) key or `GEMINI_API_KEY` environment variable.

## License

MIT
