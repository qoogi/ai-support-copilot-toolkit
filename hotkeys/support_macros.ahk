; =====================================================================
; AI Support Copilot — Text Expander (AutoHotkey v2)
; Auto-generated: 2026-12-08 22:26 via scripts/sync.py
; Usage: type trigger (e.g. ;hi) + Space/Enter in any chat tool.
; Uses clipboard paste so it works cleanly across all keyboard layouts.
; Hotkey: Ctrl+Alt+R reloads this script.
; =====================================================================
#Requires AutoHotkey v2.0
#SingleInstance Force

^!r::Reload

PasteMacro(txt) {
    saved := ClipboardAll()
    A_Clipboard := ""
    A_Clipboard := txt
    if ClipWait(1) {
        Send "^v"
        Sleep 120
    }
    A_Clipboard := saved
}

; Greeting [General]
:O:;hi:: {
    PasteMacro("Hello! Thank you for contacting Support. How can I assist you today?")
}

; Hold / Checking (2–3 min) [General]
:O:;wait:: {
    PasteMacro("Thank you for your patience! I am checking the details on your account right now — please bear with me for 2–3 minutes.")
}

; Still Checking (Follow-Up) [General]
:O:;more:: {
    PasteMacro("Thank you for waiting! I am still reviewing the logs to make sure I give you accurate information — I will be right back with an update in another couple of minutes.")
}

; Ask for Details / Screenshot [General]
:O:;info:: {
    PasteMacro("To help me look into this right away, could you please share the exact date and amount of the transaction along with a screenshot or PDF receipt showing the details?")
}

; Clarification / Anything Else [General]
:O:;clear:: {
    PasteMacro("Please let me know if everything is clear or if there is anything else I can assist you with today!")
}

; Friendly Closing [General]
:O:;bye:: {
    PasteMacro("Thank you for reaching out! If you ever need help again, we are here 24/7. Wishing you a great rest of your day!")
}

; Password Reset / Login Help [Account]
:O:;pass:: {
    PasteMacro("I would be happy to help you get back into your account! Please click `"Forgot Password`" on the login screen to request a fresh reset link, and be sure to check your Spam or Junk folder as well. If you still do not receive the email within 5 minutes, let me know and we will check it together.")
}

; Technical / Cache Troubleshooting [Account]
:O:;tech:: {
    PasteMacro("I am sorry for the technical trouble! Please try clearing your browser cache and cookies, disabling any ad blockers or VPNs, and opening the site in an Incognito/Private window (or switching between Wi-Fi and mobile data). If the issue continues, please share your device, browser, and a screenshot of the error so I can escalate it to our Technical Team.")
}

; Card Deposit Declined [Fiat Payments]
:O:;carddec:: {
    PasteMacro("I am sorry your {METHOD} deposit of {AMOUNT} {CURRENCY} did not go through. Our payment log shows the transaction was declined by your card issuer or 3D Secure verification. Many banks restrict gaming transactions by default, so we recommend checking with your bank or trying an alternative method such as an E-Wallet or Instant Banking.")
}

; Card Charged / Pending Authorization [Fiat Payments]
:O:;preauth:: {
    PasteMacro("I completely understand your concern seeing {AMOUNT} {CURRENCY} on your statement! I have checked our payment logs and confirmed that the transaction failed and was never captured by us. Your bank placed a temporary pending authorization hold, which is automatically released back to your balance within 3–7 business days depending on your card issuer.")
}

; E-Wallet Deposit Missing [Fiat Payments]
:O:;ewallet:: {
    PasteMacro("I understand how frustrating it is when a deposit does not appear right away. Could you please share a full-screen screenshot from your {METHOD} account showing the Transaction ID, amount ({AMOUNT} {CURRENCY}), date, completed status, and sender name/email? Once I have that, I will immediately escalate it to our Payments Team to trace.")
}

; Bank / SEPA Transfer Pending [Fiat Payments]
:O:;sepa:: {
    PasteMacro("Thank you for reaching out about your bank transfer of {AMOUNT} {CURRENCY}. Standard SEPA transfers take 1–3 business days (excluding weekends and bank holidays), and international wires take 3–5 business days. If that timeframe has passed — or if the payment reference was left blank — please upload your PDF bank receipt so our Payments Team can locate and credit it right away.")
}

; Withdrawal Pending Review [Withdrawals]
:O:;wdrev:: {
    PasteMacro("I have checked your {METHOD} withdrawal of {AMOUNT} {CURRENCY}, and it is currently in our Finance Team's review queue. Standard processing takes up to 24–48 hours while routine verification and security checks are completed. You will receive an email confirmation the moment it is released.")
}

; Withdrawal Approved / Sent [Withdrawals]
:O:;wdsent:: {
    PasteMacro("Good news! Your {METHOD} withdrawal of {AMOUNT} {CURRENCY} has already been approved and sent from our side. Depending on your payment provider, funds arrive within 0–24 hours for E-Wallets, 1–5 business days for Visa/Mastercard, or 2–5 business days for Bank/SEPA transfers (excluding weekends and bank holidays).")
}

; Card Withdrawal ARN Request [Withdrawals]
:O:;arn:: {
    PasteMacro("Since more than 5 business days have passed since your card withdrawal of {AMOUNT} {CURRENCY} was processed, I am escalating this to our Payments Team right now to retrieve the Acquirer Reference Number (ARN). Once we send you the ARN, your bank can use it to trace and post the funds directly.")
}

; Closed-Loop Payout Policy [Withdrawals]
:O:;closedloop:: {
    PasteMacro("In line with anti-money laundering regulations and card-scheme rules, withdrawals must be sent back to the same payment method used for your deposits (Closed-Loop Policy). Please select your original deposit method in the cashier — or, if that method does not support payouts, choose a verified Bank Transfer / SEPA option and I will be glad to guide you through it.")
}

; AML Deposit Rollover Required [Withdrawals]
:O:;rollover:: {
    PasteMacro("Before a withdrawal can be processed, all real-money deposits must meet our standard anti-money laundering rollover requirement. Please check your wagering progress in your account cashier, and once the remaining turnover is completed, your withdrawal request can go right through.")
}

; Standard KYC Verification [KYC / Risk]
:O:;kyc:: {
    PasteMacro("To keep your account secure and meet licensing requirements, we need to complete standard verification before processing payouts. Please upload clear, uncropped photos of your valid Photo ID, a Proof of Address issued within the last 3 months, and Proof of Payment (for cards, please cover the middle 6 digits and CVV) via your Verification Portal. Reviews typically take 24–48 hours.")
}

; KYC Document Rejected [KYC / Risk]
:O:;kycrej:: {
    PasteMacro("Thank you for uploading your documents! Our Verification Team was unable to accept the latest file because key details were unclear, cropped, or outside the 3-month validity window. Please upload a fresh, sharp photo showing all four corners (or an original PDF bank statement) in your Verification Portal so we can complete your review quickly.")
}

; Source of Funds (SoF) Request [KYC / Risk]
:O:;sof:: {
    PasteMacro("I understand that additional verification can feel inconvenient, and I appreciate your cooperation. As a licensed operator, we are legally required to carry out routine Source of Funds checks at certain activity levels. Everything you submit is handled strictly confidentially by our Compliance Team — once uploaded via the Verification Portal, they will review it as quickly as possible.")
}

; Account Under Review (Risk Hold) [KYC / Risk]
:O:;risk:: {
    PasteMacro("Your account is currently undergoing a standard security and compliance review in accordance with our Terms & Conditions and regulatory obligations. No further action is required from you at this moment unless our team contacts you for additional documents, and you will be notified by email as soon as the review is finalized.")
}

; Lost 2FA / Security Reset [KYC / Risk]
:O:;2fa:: {
    PasteMacro("For your account's security, two-factor authentication can only be reset after verifying your identity. Please submit a clear photo of your government-issued ID together with a selfie holding a handwritten note showing today's date, and I will escalate this to our Verification Team right away.")
}

; Welcome / Deposit Bonus Missing [Bonuses]
:O:;bonusmiss:: {
    PasteMacro("I have checked your recent deposit of {AMOUNT} {CURRENCY}. Please note that deposit bonuses require opting in or entering the promo code before depositing, meeting the minimum deposit amount, and using an eligible payment method (certain e-wallets such as Skrill or Neteller may be excluded per promo terms). Let me verify your eligibility right away!")
}

; Wagering & Max Bet Explanation [Bonuses]
:O:;wager:: {
    PasteMacro("While a bonus is active, the bonus balance must be wagered the required number of times before converting to withdrawable cash. Please also keep in mind that slot games usually contribute 100% (table and live games contribute less) and the maximum allowed bet per spin/hand during active wagering is strictly enforced per our Bonus Terms.")
}

; Max Cashout Cap Applied [Bonuses]
:O:;maxcap:: {
    PasteMacro("Congratulations on completing your wagering! Please note that this promotion carried a maximum cashout/conversion cap as stated in the Bonus Terms, so once wagering finished, the system automatically adjusted the converted real-money balance to the maximum eligible payout amount.")
}

; Free Spins Troubleshooting [Bonuses]
:O:;fs:: {
    PasteMacro("I have checked your Free Spins! Please open the eligible slot game directly from your `"My Bonuses / Rewards`" section (and refresh your browser cache if needed) so the spins load properly. Also keep in mind that Free Spins batches must be activated and played before their expiry timer ends.")
}

; Slot Round Stuck / Disconnected [Games & Live]
:O:;slot:: {
    PasteMacro("Please do not worry — slot results are recorded immediately on the certified game provider's server, so a disconnection never erases a valid win. Please close the game completely, wait 2–5 minutes, and reopen the exact same slot to resume the round. If it remains stuck, share the Game Name and approximate time (UTC) and I will escalate it to our Technical Team.")
}

; Live Casino Issue / Dealer Review [Games & Live]
:O:;live:: {
    PasteMacro("I am sorry for the disruption during your Live Casino session! If a disconnection occurs after a bet is confirmed, the round completes automatically on the studio server and any winnings are credited to your balance. If you believe there was a dealer or table error, please share the Table Name, Round ID, and approximate time (UTC) so we can request an official studio video review.")
}

; RTP / "Games Are Rigged" De-escalation [Games & Live]
:O:;rng:: {
    PasteMacro("I completely understand how discouraging a cold streak can feel. Every game on our platform is hosted directly by licensed third-party providers and powered by independently audited Random Number Generators (RNG) — neither we nor any support agent can influence outcomes. RTP is measured across millions of spins, so short-term results can vary significantly.")
}

; Responsible Gaming Tools [De-escalation & RG]
:O:;rg:: {
    PasteMacro("Your well-being always comes first. You can set daily, weekly, or monthly deposit, loss, and session limits — or take a temporary Cooling-Off break — at any time directly in your Account Settings. If you would like me to assist with setting a break or self-exclusion right now, just let me know and I will handle it immediately.")
}

; Permanent Self-Exclusion Confirmation [De-escalation & RG]
:O:;selfex:: {
    PasteMacro("Thank you for letting us know — your well-being is our top priority. I am processing your self-exclusion request immediately, and all promotional communications will be stopped as well. Please note that self-exclusion cannot be reversed once applied. If you would like free, confidential support, organizations such as Gambling Therapy (gamblingtherapy.org) and GamCare are available 24/7.")
}

; Empathetic De-escalation [De-escalation & RG]
:O:;calm:: {
    PasteMacro("I truly understand how frustrating this situation is, and I am very sorry for the inconvenience it has caused. I want to make sure this is handled properly and transparently for you — here is exactly where things stand right now and the next step we are taking.")
}

; Escalated to Specialist Team [De-escalation & RG]
:O:;esc:: {
    PasteMacro("I have gathered all the details and escalated your case to our specialist team for priority review. You do not need to repeat anything — we will notify you by email as soon as there is an update. Thank you very much for your patience!")
}

; Formal Complaint / ADR Info [De-escalation & RG]
:O:;adr:: {
    PasteMacro("You always have the right to submit a formal complaint. Please send the full details of your case to our dedicated Complaints Team at complaints@yourdomain.com, where it will be formally reviewed per our Complaints Procedure. If you remain dissatisfied after our final decision, you also have free access to our independent ADR (Alternative Dispute Resolution) provider listed in our Terms & Conditions.")
}

; Abusive Language Warning (Strike 2) [De-escalation & RG]
:O:;abuse:: {
    PasteMacro("I genuinely want to help resolve your issue, and I understand you are frustrated. However, I must kindly ask that we keep our conversation respectful — if abusive language continues, I will have to end this chat session.")
}

; Crypto: Request TxID [Crypto]
:O:;tx:: {
    PasteMacro("Could you please share the Transaction ID (TxID / hash) and the network you used (for example, TRC-20, ERC-20, BEP-20, or BTC) so I can check your {AMOUNT} {COIN} transfer on the blockchain right away?")
}

; Crypto: Deposit Pending Confirmations [Crypto]
:O:;deppend:: {
    PasteMacro("I have located your {AMOUNT} {COIN} deposit on the {NETWORK} network! It is currently awaiting the required blockchain confirmations. As soon as the network finishes confirming it, the funds will be credited to your balance automatically.")
}

; Crypto: Wrong Network / Missing Memo [Crypto]
:O:;wrongnet:: {
    PasteMacro("I checked the transaction on the blockchain and noticed it was sent via an unsupported network or without the required Memo/Tag. I am escalating this to our Crypto Recovery Team to check if manual recovery is technically possible. Please note that recovery is not guaranteed and may carry a processing fee if feasible.")
}

; Crypto: Deposit Below Minimum [Crypto]
:O:;belowmin:: {
    PasteMacro("I checked your {COIN} deposit on {NETWORK}, and it was sent below the minimum deposit amount displayed on the deposit page. Deposits below the minimum threshold are not credited automatically by the payment gateway — please check the displayed minimum carefully before future transfers.")
}
