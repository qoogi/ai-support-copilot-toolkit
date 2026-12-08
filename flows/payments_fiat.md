<!-- tag: Payments & Banking -->
# Fiat Deposits, Withdrawals & Banking SOP

> Primary payment procedures for standard online casinos: Visa / Mastercard, Apple Pay / Google Pay, E-Wallets (Skrill, Neteller, PayPal, MiFinity, Jeton), and SEPA / Bank Transfers.

---

## Card Deposit Declined (Visa / Mastercard / Apple Pay)
- **Check in Admin:** PSP / Gateway decline code (e.g., `Do Not Honor`, `3DS Authentication Failed`, `Insufficient Funds`, `Issuer Declined Gaming MCC 7995`, `AVS/CVV Mismatch`, `Card Expired`).
- **Common Causes & L1 Advice:**
  - **Bank Gambling Block (MCC 7995):** Many retail banks block gaming transactions by default. Advise the player to contact their bank or use an alternative method (E-wallet, Apple Pay, Instant Banking).
  - **3D Secure (3DS) Timeout / Failure:** Ensure banking app push notifications or SMS OTP are enabled, disable pop-up blockers, and retry once.
  - **Third-Party Card:** Deposits must come from a card in the **account holder's own name**. Cards belonging to friends/family are blocked and can trigger KYC/Compliance review.
- **Escalation:** `Payments & Finance L2` only if multiple valid methods fail with a gateway technical error (`5xx` / processor timeout).

---

## Card Charged But Not Credited (Pending Authorization / Drop)
- **Check in Admin:** Payment log status (`Failed`, `Abandoned`, `Expired`, or `Pending 3DS`) vs settled capture.
- **Core Rule:** When a card payment fails mid-flow, the bank often places a temporary **Pending Authorization (Pre-Auth Hold)**. No funds were captured by the casino.
- **Resolution (L1):**
  - If Admin shows `Failed / Expired` (never captured): reassure the player that the casino did not receive the funds and the bank automatically releases pending holds within **3–7 business days** (depends on card issuer).
  - If Admin shows `Settled / Captured` OR player provides a **bank statement showing a posted/settled debit (not pending)** after 24 hours → escalate to `Payments & Finance L2` with screenshot/PDF statement, exact amount, date, and last 4 card digits.

---

## E-Wallet Deposit Missing (Skrill / Neteller / PayPal / MiFinity)
- **Check in Admin:** Deposit log for transaction ID, PSP callback status (`Pending`, `Failed`, `Name Mismatch`).
- **Common Issues:**
  - **Name / Email Mismatch:** E-wallet account owner must match the casino account holder.
  - **Delayed PSP Callback:** Usually clears within 15–30 minutes.
- **What to Request Before Escalating:**
  - Full-screen screenshot of the E-wallet transaction showing: **Transaction ID**, **Amount & Currency**, **Date/Time**, **Status (Completed)**, and **Sender Email/Name**.
- **Escalation:** `Payments & Finance L2` if not credited after 30 minutes with valid proof of completed payment.

---

## Bank Transfer / SEPA / Instant Banking Deposit Pending
- **Standard Timeframes:**
  - **Instant Banking / Open Banking (Trustly, Rapid Transfer, Volt):** Instant to 2 hours (occasionally next business day if bank holds for review).
  - **SEPA Transfer (EUR):** 1–3 business days (excludes weekends & bank holidays).
  - **SWIFT / International Wire:** 3–5 business days.
- **Common Delay Causes:** Missing or incorrect **Payment Reference Code** (prevents automatic matching) or sending from a joint/third-party bank account.
- **Escalation:** `Payments & Finance L2` after the standard timeframe passes (or immediately if player omitted the reference code) — attach PDF bank transfer receipt showing IBAN, sender name, amount, date, and reference.

---

## Withdrawal Processing Phases & Standard Timeframes
- **Phase A — Internal Review (`Pending` / `In Review`):**
  - Finance & KYC team checks account verification, bonus wagering completion, AML rollover, and payment method ownership.
  - Typical internal SLA: **up to 24–48 hours** (longer if KYC or SoF documents are requested).
- **Phase B — Approved & Sent (`Processed` / `Completed`):**
  - Once released by Finance, arrival depends on the payment provider:
    - **E-Wallets (Skrill, Neteller, PayPal, MiFinity):** Instant to 24 hours.
    - **Visa / Mastercard (OCT / Refund):** **1–5 business days** (excludes weekends/holidays).
    - **SEPA / Bank Transfer:** **2–5 business days**.
- **ARN (Acquirer Reference Number) Tracking:**
  - If a card withdrawal is `Completed` in Admin and has **not arrived after 5 full business days**, escalate to `Payments & Finance L2` to request the **ARN** so the player's bank can trace the funds.

---

## Closed-Loop Withdrawal Policy (Return-to-Source)
- **Rule:** Due to AML regulations and card-scheme rules, withdrawals must be processed back to the **same payment method used for depositing** (at least up to the total deposited amount).
- **Exceptions:** If the deposit method does not support payouts (e.g., Paysafecard, certain Mastercard/Apple Pay issuers, voucher methods), the player may withdraw via **Bank Transfer / SEPA** or verified **E-Wallet** after completing payment method verification.
- **Never promise** an exception on L1 — explain the regulatory requirement clearly and guide them to select the matching method or verified Bank Transfer.

---

## AML Deposit Rollover & Canceling Pending Withdrawals
- **AML Deposit Rollover (Anti-Money Laundering):**
  - Standard casinos require every real-money deposit to be wagered **1x** (sometimes up to **3x** depending on license/jurisdiction) before withdrawal.
  - This is a regulatory anti-money laundering rule — NOT a bonus wagering rule.
  - If unmet: explain remaining wager amount clearly (use the Rollover Calculator). Some operators allow withdrawal with a processing fee if unmet; verify local policy before quoting fees.
- **Cancel / Reverse Pending Withdrawal:**
  - Check local regulatory rules first! In strict jurisdictions (e.g., UKGC), **reverse withdrawals are strictly prohibited** by law.
  - Where permitted, a withdrawal can only be canceled while still in `Pending` status (before Finance approves it). Once `Processed`, it cannot be reversed.

---

## Chargebacks & Payment Disputes
- **Rule:** Filing a chargeback with a bank while funds were legitimately deposited/played breaches T&Cs.
- **Check in Admin:** Chargeback flag / Risk lock.
- **L1 Handling:**
  - Remain calm, neutral, and factual. Do not argue or accuse.
  - Account remains restricted while `Payments & Risk` reviews the dispute with the payment processor.
  - Escalate immediately to `Payments & Finance L2` + `Risk & Compliance` with transaction IDs and player statement.
