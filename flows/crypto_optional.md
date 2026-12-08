<!-- tag: Crypto (Add-on) -->
# Optional Crypto & Blockchain Payments SOP

> **Optional Add-on Module:** Enable **₿ Crypto Mode** in the Cockpit header if your casino supports cryptocurrency deposits and withdrawals. Classic fiat-only casinos can keep Crypto Mode disabled.

---

## Crypto Deposit Missing (Pending / Unconfirmed)
- **Check in Admin:** Crypto Deposit History for TxID, status (`Pending`, `Confirming`, `Credited`), coin, network, and amount.
- **Check on Explorer:** Verify `Confirmed` status, confirmation count, exact recipient wallet address, and token contract.
- **L1 Action:**
  - If `Unconfirmed` / `Pending` on blockchain → reassure the player; funds credit automatically once required confirmations complete (network speed is controlled by the blockchain, not the casino).
  - If `Confirmed` on blockchain to the exact user deposit address & supported network, and >30–60 minutes passed → escalate to `Crypto & Blockchain Recovery` with TxID, Coin, Network, and Amount.

---

## Wrong Network, Unsupported Token or Missing Memo/Tag
- **Wrong Network / Unsupported Token:**
  - Example: sending USDT via BEP-20 to an ERC-20-only address, or sending an unsupported token.
  - **NEVER promise guaranteed recovery.** Explain recovery requires manual engineering review, may carry a recovery fee, and is not always technically possible.
  - Escalate to `Crypto & Blockchain Recovery` with TxID, Coin, Network Sent, Expected Network, and Amount.
- **Missing or Wrong Memo / Destination Tag (XRP, XLM, TON, EOS, BNB Beacon):**
  - Pooled wallets require the exact Memo/Tag to credit the user's account automatically.
  - Request TxID + screenshot from the sending wallet/exchange showing the transfer details, then escalate to `Crypto & Blockchain Recovery`.

---

## Crypto Deposit Below Minimum & Withdrawals
- **Below Minimum Deposit:** Deposits under the displayed minimum threshold are not auto-credited by the gateway and cannot be topped up by sending a second deposit; check operator recovery policy before escalating.
- **Crypto Withdrawal Pending (Internal Review):** Still in Finance/KYC/AML queue (typical SLA up to 24h) — no TxID issued yet.
- **Crypto Withdrawal Sent (TxID Issued):** Once broadcasted, provide the TxID and Explorer link. The casino cannot cancel, reverse, or speed up a broadcasted blockchain transaction.

---

## Common Crypto Networks Reference

| Network | Address Format | Typical Confirmation | Memo / Tag? |
|---|---|---|---|
| **BTC (Bitcoin)** | `1...`, `3...`, `bc1...` | 10–60 min (1–3 conf) | No |
| **ETH (ERC-20)** | `0x...` (42 chars) | 1–5 min | No |
| **TRX (TRC-20)** | `T...` (34 chars) | 1–3 min | No |
| **BSC (BEP-20)** | `0x...` (42 chars) | 1–3 min | No |
| **SOL (Solana)** | Base58 (32–44 chars) | < 1 min | No |
| **TON** | `UQ...` / `EQ...` | < 1 min | **YES (Critical!)** |
| **XRP / XLM** | `r...` / `G...` | < 1 min | **YES (Critical!)** |
