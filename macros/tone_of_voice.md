# Tone of Voice & Support Macros (Demo)

> **Auto-Sync Format:** Each macro uses `### Title [cat: Category | key: ;trigger]` followed by a `> ...` quote block. Edit visually in **Studio Mode (`start.bat`)** or edit this file directly and run `sync.bat`.

## Core Principles
- **Clear, empathetic, concise Support English** — friendly and professional, never robotic.
- **Empathy first → clear action/explanation → concrete next step.**
- **Never blame the customer** or disclose internal risk/compliance/anti-fraud mechanisms.
- **Never promise unverified SLAs** or guaranteed fund recovery.

---

### Greeting (Friendly) [cat: General | key: ;hi]
> Hello! Thank you for reaching out to Support. I'll be happy to look into this for you right away — could you please share a few details about what happened?

### Hold / Checking System [cat: General | key: ;wait]
> Thank you for the details! Please give me {TIME} while I check this in our system — I'll be right back with an update.

### Request TxID & Network [cat: Crypto | key: ;tx]
> To check your {COIN} transfer as quickly as possible, could you please share the Transaction ID (TxID / hash), the exact network used ({NETWORK}), and a screenshot from your sender wallet?

### Deposit Pending (Confirmations) [cat: Crypto | key: ;deppend]
> I can see your {AMOUNT} ({COIN}) deposit on {NETWORK} is currently waiting for standard blockchain confirmations. Once the required confirmations are completed, it will be credited to your balance automatically.

### Wrong Network / Missing Memo [cat: Crypto | key: ;wrongnet]
> I can see your {COIN} transfer was sent via {NETWORK} (or without the required Memo/Tag). Please share the TxID and a screenshot from your sender wallet showing the sender address and transfer details so our specialized team can check recovery options.

### Withdrawal Processing [cat: Crypto | key: ;wdpend]
> Thank you for checking in! Your {AMOUNT} ({COIN}) withdrawal is currently in our standard processing queue. You will see the TxID in your history as soon as it broadcasts to the {NETWORK} network.

### KYC Under Review [cat: KYC | key: ;kyc]
> Your verification documents are currently under standard review by our Compliance team (typically 24–48 hours). We will notify you by email as soon as the check is complete.

### De-escalation (Empathetic) [cat: De-escalation | key: ;calm]
> I completely understand how frustrating it is to wait when it comes to your funds, and I'm truly sorry for the inconvenience. I'm taking a close look at your case right now so we can get this moving for you as quickly as possible.

### Escalation Confirmation [cat: Escalations | key: ;esc]
> Thank you for your patience! I have gathered all the verified details and escalated your case to our specialized team for priority review. As soon as we have an update, we will reach out to you immediately.

### Closing (Warm) [cat: General | key: ;bye]
> Is there anything else I can assist you with today? Wishing you a great rest of your day!
