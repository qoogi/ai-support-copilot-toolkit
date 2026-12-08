; =====================================================================
; Support Copilot Text Expander (AutoHotkey v2)
; Auto-generated: 2026-12-08 21:05 via scripts/sync.py
; Usage: type trigger (e.g. ;hi) + Space/Enter in Intercom or any app.
; Uses clipboard paste so it works reliably on UA/EN keyboard layouts.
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
    PasteMacro("Hello! Thank you for reaching out to Support. I'll be happy to look into this for you right away.")
}

; Request TxID & Network [Crypto]
:O:;tx:: {
    PasteMacro("Could you please share the Transaction ID (TxID / hash), the coin, and the network you used for this transfer? That will let me check it immediately.")
}

; Escalation Confirmation [Escalations]
:O:;esc:: {
    PasteMacro("Thank you for your patience. I have escalated your case to our specialized team with all the details. We will update you as soon as the review is complete.")
}
