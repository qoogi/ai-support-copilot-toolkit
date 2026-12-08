; =====================================================================
; AI Support Copilot — Text Expander (AutoHotkey v2)
; Auto-generated: 2026-12-08 21:36 via scripts/sync.py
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

; Greeting (Friendly) [General]
:O:;hi:: {
    PasteMacro("Hello! Thank you for reaching out to Support. I'll be happy to look into this for you right away — could you please share a few details about what happened?")
}

; Hold / Checking System [General]
:O:;wait:: {
    PasteMacro("Thank you for the details! Please give me {TIME} while I check this in our system — I'll be right back with an update.")
}

; Request TxID & Network [Crypto]
:O:;tx:: {
    PasteMacro("To check your {COIN} transfer as quickly as possible, could you please share the Transaction ID (TxID / hash), the exact network used ({NETWORK}), and a screenshot from your sender wallet?")
}

; Deposit Pending (Confirmations) [Crypto]
:O:;deppend:: {
    PasteMacro("I can see your {AMOUNT} ({COIN}) deposit on {NETWORK} is currently waiting for standard blockchain confirmations. Once the required confirmations are completed, it will be credited to your balance automatically.")
}

; Wrong Network / Missing Memo [Crypto]
:O:;wrongnet:: {
    PasteMacro("I can see your {COIN} transfer was sent via {NETWORK} (or without the required Memo/Tag). Please share the TxID and a screenshot from your sender wallet showing the sender address and transfer details so our specialized team can check recovery options.")
}

; Withdrawal Processing [Crypto]
:O:;wdpend:: {
    PasteMacro("Thank you for checking in! Your {AMOUNT} ({COIN}) withdrawal is currently in our standard processing queue. You will see the TxID in your history as soon as it broadcasts to the {NETWORK} network.")
}

; KYC Under Review [KYC]
:O:;kyc:: {
    PasteMacro("Your verification documents are currently under standard review by our Compliance team (typically 24–48 hours). We will notify you by email as soon as the check is complete.")
}

; De-escalation (Empathetic) [De-escalation]
:O:;calm:: {
    PasteMacro("I completely understand how frustrating it is to wait when it comes to your funds, and I'm truly sorry for the inconvenience. I'm taking a close look at your case right now so we can get this moving for you as quickly as possible.")
}

; Escalation Confirmation [Escalations]
:O:;esc:: {
    PasteMacro("Thank you for your patience! I have gathered all the verified details and escalated your case to our specialized team for priority review. As soon as we have an update, we will reach out to you immediately.")
}

; Closing (Warm) [General]
:O:;bye:: {
    PasteMacro("Is there anything else I can assist you with today? Wishing you a great rest of your day!")
}
