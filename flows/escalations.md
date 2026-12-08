<!-- tag: Escalations -->
# Escalation Matrix, Formal Complaints & Ticket SOP

> Never escalate when L1 can resolve the case using documented rules. Always include complete, verified facts so L2 can act in one touch without bouncing the ticket back.

---

## L2 Department Routing Matrix

| Department | When to Escalate | Mandatory Ticket Fields |
|---|---|---|
| **Payments & Finance L2** | Settled card/e-wallet/SEPA deposit missing >SLA, ARN request (>5 b.d. after completed card payout), payout stuck in `Pending` >48h, payment processor error | User ID, Payment Method, Amount & Currency, Transaction/Ref ID, Last 4 digits (cards), Date/Time (UTC), Bank/E-wallet PDF receipt |
| **KYC & Verification** | Documents pending >48h, manual SoF/EDD review, email/phone/DOB change with verified ID, lost 2FA reset | User ID, Document Type (ID/PoA/PoP/SoF), Upload Timestamp, Exact Request / Discrepancy |
| **Risk, Fraud & Compliance** | Account under review >SLA, compromised account (**URGENT**), chargeback alert, duplicate account consolidation, restricted GEO balance resolution | User ID, Issue Type, Priority (`Urgent` for hack), Brief Neutral Summary (NO promises made to player) |
| **Game Providers & Technical L2** | Slot round stuck >15 min, Live Casino dealer error/dispute, verified balance mismatch, repeatable site/app bug | User ID, Game Name, Provider, Round ID, UTC Timestamp, Bet/Win Amount, Device/Browser, Screenshot |
| **Sportsbook Trading** | Suspected incorrect settlement, delayed grading >2h after official result, void/postponement dispute | User ID, Bet Slip ID, Event, Market, Selection, Settled Status vs Expected Result |
| **VIP & Responsible Gaming** | Self-exclusion lock request (**URGENT** if L1 cannot lock), self-harm/distress mention (**URGENT**), VIP tier/host escalation | User ID, Exact Player Quote (verbatim for RG), Urgency Level, Actions Already Taken |
| **Crypto & Blockchain Recovery *(Optional Add-on)*** | Confirmed crypto deposit not credited, wrong network / missing Memo/Tag recovery assessment, broadcasted withdrawal stuck | User ID, Coin, Network, Amount, TxID, Destination Address, Explorer Status |

---

## Formal Complaints, Disputes & External ADR
- **When a Player Requests a Formal Complaint or Regulator / ADR:**
  - Never dismiss, argue, or block a player from filing a formal complaint.
  - Provide the official **Complaints Email** (e.g., `complaints@yourdomain.com`) and explain the standard internal complaints review SLA (typically **8–14 business days** for a formal written response).
  - If the player remains dissatisfied after final internal resolution, licensed casinos provide free access to an independent **ADR (Alternative Dispute Resolution)** body (e.g., eCOGRA, IBAS, ThePOGG, Pardee Consulta) as listed in the site footer / Terms & Conditions.

---

## Mandatory Escalation Ticket Template (Copy & Fill)

```text
Department: [Payments & Finance L2 / KYC & Verification / Risk & Compliance / Game Providers L2 / Sportsbook Trading / VIP & RG / Crypto Recovery]
Priority: [Normal / High / URGENT]
User ID: [ID]
Issue Type: [Short category]
Payment / Game / Ref Details: [Method, Amount & Currency, Transaction/Round/Bet ID, Date UTC]
Summary: [2–3 crisp, factual sentences describing what happened]
Checks Completed (L1):
- Checked Admin logs / transaction & account status
- Verified [KYC / rollover / bonus / provider log / proof attached]
Requested Action: [Exact single action needed from L2]
```
