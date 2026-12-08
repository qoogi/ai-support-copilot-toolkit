# Deposits & Withdrawals SOP (Demo)

## 1. Missing Crypto Deposit (Pending / Delayed)
- **Check first:** Request TxID (or explorer link), coin, network, and exact amount.
- **Verify in Explorer:** Confirm status (`Success / Confirmed` vs `Pending / Failed`), destination address, network match, minimum deposit threshold, and Memo/Destination Tag (required for XRP, TON, XLM).
- **Escalation:** If `Confirmed` on-chain for >30 min with matching address, network, and above minimum → escalate to **Payments L2** with TxID + user ID.

## 2. Wrong Network / Cross-Chain Deposit
- Never promise instant recovery.
- Check if the sent network is EVM-compatible with the deposit address (`0x...`) and verify internal recovery eligibility.
- Escalate to **Payments / Tech Recovery** with TxID, sender address, token contract, and amount.

## 3. Withdrawal Stuck in Pending
- **No TxID yet:** Withdrawal is in platform queue (automated check, Risk/KYC review, or hot-wallet replenishment). Do not disclose internal Risk triggers.
- **TxID exists:** Funds are already broadcast to the blockchain; share the explorer link and explain network confirmations.
