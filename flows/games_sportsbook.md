<!-- tag: Games & Sportsbook -->
# Casino Games, Live Casino & Sportsbook SOP

## 1. Stuck Slot Round / Disconnected Game
- **Step 1 — Basic Troubleshooting:** Ask the player to clear browser cache/cookies, log out and back in, or reopen the same slot (many unfinished bonus rounds auto-resume upon reload).
- **Step 2 — Check Admin Round History:** Verify whether the round shows `Completed`, `Open / Pending`, or `Rolled Back` (refunded).
- **Step 3 — Escalate if Stuck >30 min:** Collect **Game Name**, **Provider** (e.g., Pragmatic Play, Evolution, Hacksaw), **Round ID / Session ID**, **exact UTC timestamp**, and **screenshot/screen recording** → escalate to **Game Providers / Tech L2**.

## 2. Provably Fair & RNG Fairness Questions
- **Original / Crash / Dice Games:** Use cryptographic **SHA-256 Provably Fair** verification (Server Seed hash shown before bet + Client Seed + Nonce → verifiable after seed rotation).
- **Third-Party Slots & Live Casino:** Hosted directly on licensed provider servers with independently audited RNGs — the casino operator cannot alter individual spin outcomes.

## 3. Sportsbook Settlement Rules (Top Disputes)
- **Accepted Bets Are Final:** Once confirmed in "My Bets", stakes cannot be canceled, edited, or refunded due to user error/duplicate click.
- **Regular Time vs Overtime:** Unless the market explicitly includes `(incl. OT)` or is a progression market (`To Qualify`), Football/Basketball/Hockey markets settle on **Regular Time** (90 min + stoppage time for Football).
- **Bet Builder / Same-Game Multi:** If **any** leg loses → the entire Bet Builder settles as **Lost** (even if another leg is Void!). If no leg loses and 1+ leg is Void → the Bet Builder settles as **Void**.
- **Cash Out & Voided Bets:** Cashed-out and canceled bets are excluded from wagering progress, loyalty races, and ComboBoost promos.
- **Postponed / Abandoned Events:** Typically voided if not started/completed within **48 hours** of scheduled start — **except** already completed periods or **Unconditionally Determined (Natural Conclusion)** markets (e.g., `Over 2.5 Goals` when score is already 2–1).
- **Tennis Walkover vs Retirement:**
  - *Walkover* (withdrawal before 1st point) → all match bets **Void**.
  - *Retirement* (during match) → undecided markets (like Match Winner) **Void**; unconditionally determined markets settle per Natural Conclusion (e.g., set halted at `4–4` requires min 10 games `6–4/4–6` → `Over 9.5` = Won, `Under 9.5` = Lost).
- **Free Bet vs Risk-Free Bet:**
  - *Free Bet:* pays **net profit only** (`Stake × Odds − Stake`).
  - *Risk-Free Bet:* placed with user's own balance; if it loses, the stake is refunded.
- **Escalation:** Only escalate to **Sportsbook Trading** when there is a verifiable discrepancy against official governing-body data (include **Bet ID**, **Match**, **Market**, and **official result link**).
