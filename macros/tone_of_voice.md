# Tone of Voice & Support Macros (iGaming / Crypto Casino Demo)

> **Auto-Sync Format:** Each macro uses `### Title [cat: Category | key: ;trigger]` followed by a `> ...` quote block. Edit visually in **Studio Mode (`start.bat`)** or edit this file directly and run `sync.bat`.

## Core Principles
- **Clear, empathetic, concise Support English** — friendly and professional, never robotic.
- **Empathy first → clear action/explanation → concrete next step.**
- **Never blame the customer** or disclose internal anti-fraud, risk, or compliance mechanisms.
- **Never promise unverified SLAs**, guaranteed fund recovery, or manual compensation bonuses.

---

### Greeting (Friendly) [cat: General | key: ;hi]
> Hello! Welcome to Support. I'll be happy to look into this for you right away — could you please share a few details about what happened?

### Hold / Checking System [cat: General | key: ;wait]
> Thank you for the details! Please give me {TIME} while I check this in our system — I'll be right back with an update.

### Request More Details [cat: General | key: ;more]
> To look into this as quickly as possible, could you please share a quick screenshot of what you see along with the approximate time (UTC) this occurred?

### Clear Cache & Basic Troubleshooting [cat: General | key: ;clear]
> Could you please try clearing your browser cache/cookies, refreshing the page, or opening the site in an incognito window? Let me know if the issue still persists right after!

### Closing (Warm) [cat: General | key: ;bye]
> Is there anything else I can assist you with today? Wishing you a great rest of your day!

### Request TxID & Network [cat: Crypto | key: ;tx]
> To check your {COIN} transfer as quickly as possible, could you please share the Transaction ID (TxID / hash), the exact network used ({NETWORK}), and a screenshot from your sender wallet?

### Deposit Waiting for Confirmations [cat: Crypto | key: ;deppend]
> I checked your {AMOUNT} ({COIN}) deposit on {NETWORK} and can see it is currently waiting for standard blockchain confirmations. Once the required confirmations are completed, it will be credited to your balance automatically.

### Wrong Network / Missing Memo [cat: Crypto | key: ;wrongnet]
> I can see your {COIN} transfer was sent via {NETWORK} (or without the required Memo/Tag). Please share the TxID and a screenshot from your sender wallet showing the sender address and transfer details so our specialized Recovery team can evaluate available options.

### Below Minimum Deposit [cat: Crypto | key: ;belowmin]
> I checked the transaction on {NETWORK} and unfortunately the sent amount ({AMOUNT}) is below the minimum deposit threshold for {COIN}. Deposits under the minimum cannot be credited automatically — please always double-check the minimum amount shown on the Deposit page before sending.

### Withdrawal Processing (No TxID Yet) [cat: Crypto | key: ;wdpend]
> Thank you for checking in! Your {AMOUNT} ({COIN}) withdrawal is currently in our standard processing queue. You will see the TxID in your transaction history as soon as it broadcasts to the {NETWORK} network.

### Withdrawal Sent (TxID Available) [cat: Crypto | key: ;wdsent]
> Good news — your {AMOUNT} ({COIN}) withdrawal has already been processed and broadcast to {NETWORK}! You can track it directly on the blockchain using the TxID in your history. If it shows Confirmed but hasn't appeared yet, please contact your receiving wallet/exchange with this TxID.

### AML Deposit Rollover Explanation [cat: Crypto | key: ;rollover]
> Per our standard Anti-Money Laundering (AML) policy, deposited funds must meet a basic rollover requirement (typically 1x in Casino or 3x in Sports) before a withdrawal can be unlocked. Once the remaining rollover is completed, your withdrawal will go through smoothly!

### Fiat / Card Deposit Pending [cat: Fiat | key: ;fiatpend]
> Thank you for reaching out! Card and bank transfers can occasionally take a short time to finalize on the payment provider's side. If the amount was debited from your bank and hasn't arrived yet, please share a screenshot of the payment receipt (showing amount, date/time, and last 4 digits only) so we can check with our Payments team.

### Fiat Withdrawal Processing (3–7 Business Days) [cat: Fiat | key: ;fiatwd]
> Your {AMOUNT} fiat withdrawal is currently being processed. Standard card and bank payouts typically arrive within 1–3 business days (and up to 7 business days in rare banking delays). We appreciate your patience!

### KYC Under Standard Review [cat: KYC / Risk | key: ;kyc]
> Your verification documents are currently under standard review by our Compliance team (typically 24–48 hours). You will receive an email notification as soon as the review is complete.

### KYC Document Rejected — Re-upload Guide [cat: KYC / Risk | key: ;kycrej]
> It looks like your verification document couldn't be approved because part of the image was unclear, cropped, or expired. Please upload a fresh, unedited color photo with all four corners visible, sharp readable text, and no glare — our team will review it as quickly as possible!

### Security / Risk Review (Neutral — No Tipping-Off) [cat: KYC / Risk | key: ;risk]
> Your account is currently undergoing a standard security review by our specialized team to ensure account and platform safety. While this check is in progress, certain features may be temporarily paused — we will notify you via email as soon as there is an update.

### Lost 2FA Reset Procedure [cat: KYC / Risk | key: ;2fa]
> For your security, resetting 2FA requires a quick ownership verification. Please contact us from your registered email address and complete the identity confirmation steps so our Security team can safely disable the old 2FA for you.

### Responsible Gaming / Self-Exclusion [cat: KYC / Risk | key: ;rg]
> We take responsible gaming very seriously and your well-being always comes first. You can activate a temporary cooling-off period directly in Account Settings, or request permanent self-exclusion by emailing Support from your registered email address (takes effect within 24 hours and is irreversible — please withdraw any remaining balance first). Independent help is also available anytime via Gambling Therapy and Gamblers Anonymous.

### Bonus Wagering & Max Bet Rules [cat: Bonuses | key: ;wager]
> Your bonus wagering requirement is still in progress. Please note that while a bonus is active, eligible bets must stay within the maximum bet limit and be played on qualifying games (most Slots contribute 100%, while Table/Live games and Sports typically do not count toward casino bonus wagering). You can track your exact progress anytime in the Bonus section!

### Bonus Max Cashout / Auto-Cancellation [cat: Bonuses | key: ;maxcap]
> Per our Bonus Terms, promotional bonuses carry a maximum payout cap upon claiming (any excess above the cap is automatically deducted), and requesting a withdrawal in the bonus currency before wagering is complete automatically cancels the active bonus. Let me know if you'd like me to double-check your exact bonus history!

### Stuck Slot Round — Request Details [cat: Games & Sports | key: ;slot]
> I'm sorry that happened mid-game! First, please try clearing your cache and reopening the same slot so any unfinished round can resume automatically. If it remains stuck, please share the Game Name, Provider, Round ID, approximate UTC time, and a screenshot so I can escalate it to our Technical team right away.

### De-escalation (Frustrated Player) [cat: De-escalation | key: ;calm]
> I completely understand how frustrating this situation is, and I'm truly sorry for the inconvenience. I'm taking a close look at all the details right now so we can get this resolved for you as quickly as possible.

### Escalated to Specialized Team [cat: Escalations | key: ;esc]
> Thank you for your patience! I have gathered all the verified details and escalated your case to our specialized team for priority review. As soon as we receive an update, we will notify you right away.

### Polite Warning (Abusive Language) [cat: De-escalation | key: ;abuse]
> I genuinely want to help resolve your issue as quickly as possible, so I kindly ask that we keep our conversation respectful. Please let me know how you'd like to proceed and I'll be glad to assist.
