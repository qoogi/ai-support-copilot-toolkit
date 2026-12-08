<!-- tag: Crypto / Payments -->
# Deposits & Withdrawals SOP (Crypto & Fiat)

## 1. Missing Crypto Deposit (Pending / Delayed)
- **Step 1 — Collect Details:** Ask for TxID (transaction hash or explorer link), currency, exact network used, and amount.
- **Step 2 — Check Blockchain Explorer:** Verify whether status is `Pending / Unconfirmed`, `Failed`, or `Success / Confirmed`.
- **Step 3 — Validate Deposit Parameters:** Confirm (a) destination address matches the user's assigned deposit address, (b) network matches, (c) amount is at or above the currency minimum, and (d) Memo / Destination Tag is included where required (XRP, TON, XLM, EOS).
- **Step 4 — Action:** If `Unconfirmed` → reassure user funds credit automatically once network confirmations complete. If `Confirmed` >30 min with all details valid → escalate to **Payments L2**.

## 2. Wrong Network / Cross-Chain Deposit
- **Strict Rule:** NEVER promise or guarantee fund recovery before specialist review.
- **Check:** Verify on the sent network's explorer whether the transaction is `Confirmed` and sent to the user's platform address (e.g., ERC-20 vs BEP-20 / Polygon / Arbitrum `0x...` mismatch).
- **Collect Evidence:** TxID, exact network sent, token contract/coin, amount, and sender wallet screenshot showing sender address + TxID.
- **Escalation:** Escalate to **Payments / Tech Recovery** (inform user that recovery eligibility, fee, and timeline are determined by the technical team).

## 3. Missing Memo / Destination Tag (XRP, TON, XLM, EOS)
- **Why it happens:** Shared platform deposit wallets require a unique Memo / Comment / Destination Tag to route funds to the player's account.
- **Collect Evidence:** TxID, exact amount, currency, and a clear screenshot from the sender wallet/exchange showing the sender address, destination address, and TxID.
- **Escalation:** Escalate to **Payments L2** for manual verification and crediting.

## 4. Below Minimum Deposit
- **Rule:** Every cryptocurrency has a minimum deposit threshold displayed on the Deposit page.
- **Impact:** Transfers below the minimum threshold cannot be credited automatically and are typically non-recoverable due to network consolidation costs.
- **Action:** Politely explain the minimum deposit rule without blaming the player; check internal SOP for any rare VIP or threshold-stacking exceptions before escalating.

## 5. Crypto Withdrawal Pending
- **Phase A — No TxID Generated Yet:** Withdrawal is still on the platform side (standard processing queue, KYC/Risk check, AML rollover check, or hot-wallet replenishment).
  - Check UTC creation timestamp against standard SLA (typically up to 24 hours).
  - Check for active KYC/Risk holds or unmet AML deposit rollover (**never disclose internal Risk triggers!**).
  - If clean and past SLA (>24h) → escalate to **Payments L2**.
- **Phase B — TxID Already Exists:** Funds have already been broadcast to the blockchain. Share the TxID / explorer link; if `Confirmed`, advise contacting the receiving wallet/exchange support.
- **Same-Wallet / Same-Method Rule:** Withdrawals must go back to the same payment method/wallet used for deposit; third-party wallets are prohibited.

## 6. Fiat / Card Deposits & Withdrawals
- **Declined Card Deposit:** Common causes include 3DS authentication failure, bank gambling merchant block (MCC 7995), insufficient funds, or card country mismatch. Recommend trying an alternative method or contacting the issuing bank.
- **Charged Without Credit:** Collect payment receipt/statement screenshot, exact amount, currency, UTC timestamp, and last 4 digits (never full card number!) → escalate to **Payments L2**.
- **Fiat Withdrawal SLA:** Typically 1–3 business days (up to 7 business days in exceptional banking/provider delays).
- **Chargebacks:** Strictly prohibited; filing a chargeback triggers immediate account lock and forfeiture of associated winnings.
