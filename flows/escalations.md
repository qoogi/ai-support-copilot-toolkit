<!-- tag: Escalations -->
# Escalation Matrix, SLAs & Complaints SOP

## 1. L2 Department Escalation Matrix
| Department | Scope / Case Types | Mandatory Ticket Fields | Typical SLA |
|---|---|---|---|
| **Payments / Finance** | Confirmed missing deposits (>30m), missing Memo/Tag, withdrawal pending >SLA (>24h), fiat settlement discrepancy | User ID, Coin/Fiat, Network, Amount, TxID / Receipt, Explorer Link, UTC Time | 2–12 hours |
| **Payments Recovery / Tech** | Wrong network / cross-chain crypto deposits, unsupported token transfers | User ID, TxID, Sent Network, Token Contract, Amount, Sender Wallet Screenshot | 3–7 business days |
| **KYC / Compliance** | KYC review >72h, Source of Funds (SoF) review, inactive account reactivation, GDPR data deletion requests | User ID, KYC Tier, Submission Date (UTC), Summary | 24–48 hours |
| **Risk / Anti-Fraud** | Frozen accounts, suspicious activity, lost 2FA reset, compromised accounts, chargebacks, underage (<18) | User ID, Case Summary, Confirm No Triggers Disclosed | 24–72 hours |
| **Game Providers / Tech L2** | Stuck slot rounds (>30m), Live Casino glitches, balance sync bugs, website errors | User ID, Game & Provider, Round ID, UTC Timestamp, Device/Browser, Screenshot | 2–24 hours |
| **Sportsbook Trading** | Disputed bet settlement with official result proof, stuck unsettled event >48h | User ID, Bet ID, Event/Match, Market, Official Result Source | 2–12 hours |
| **VIP / Responsible Gaming** | VIP transfer applications, high-roller requests, permanent self-exclusion escalations | User ID, Loyalty Tier, Request Summary, Registered Email Check | 2–24 hours |

## 2. Formal Complaints & ADR Procedure
- **Step 1 — Internal Resolution:** Direct formal complaints to the official Support email from the user's Registered Email Address with full details and screenshots.
- **Step 2 — Dispute Window:** Sports/game settlement disputes must be raised within the documented dispute window (typically 72 hours – 14 days).
- **Step 3 — External ADR:** If unresolved internally after final management review, customers may escalate to the platform's licensed Alternative Dispute Resolution (ADR) body listed in the Terms of Service.

## 3. Escalation Ticket Template
```text
Department: [Payments / KYC / Risk / Tech / Sportsbook / VIP]
Issue Type: [Concise category]
User ID: [fill in admin]
Asset / Network / Amount: [e.g. USDT / TRC-20 / 250 USDT]
TxID / Round ID / Bet ID: [hash or ID]
Summary: [1–2 objective sentences]
L1 Checks Completed: [Explorer status, admin checks, evidence collected]
Requested Action: [Exact action needed from L2]
```
