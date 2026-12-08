# Escalation Matrix & Ticket Standard (Demo)

| Department | Scope | Required Fields |
|---|---|---|
| **Payments L2** | Confirmed uncredited deposits, missing Memo/Tag, stuck withdrawals without TxID | User ID, Coin, Network, Amount, TxID, Explorer Link |
| **Risk / KYC** | Account holds, 2FA reset verification, compliance reviews | User ID, Ticket Reason, Verification Status |
| **Tech / Bug** | UI bugs, broken swap/staking display, API errors | User ID, Device/Browser, Timestamp (UTC), Console/Screenshot |

## Standard Internal Note Format
- **Department:** `<Payments L2 / Risk / Tech>`
- **Issue Type:** `<Short category>`
- **Summary:** `<1-2 concise sentences>`
- **Checks Completed:** `<What L1 already verified>`
- **Requested Action:** `<Clear ask>`
