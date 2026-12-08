<!-- tag: Games & Sportsbook -->
# Slots, Live Casino & Sportsbook SOP

> Standard L1 procedures for game malfunctions, stuck rounds, Live Casino disputes, RTP/fairness complaints, and Sportsbook settlement rules.

---

## Slot Round Stuck / Disconnected Mid-Bonus
- **Check in Admin:** Game Session Logs / Round History (`Open`, `Settled`, `Voided`, `Bet` vs `Win` amounts, Round ID).
- **Important Fact:** Slot outcomes are determined on the **game provider's certified server** the instant the Spin button is pressed. Losing internet or crashing mid-animation does NOT erase a win!
- **L1 Steps:**
  1. If Admin shows `Settled`: check balance change and reassure the player with exact Round ID, timestamp (UTC), bet, and payout.
  2. If Admin shows `Open / Unfinished`: ask the player to close the game completely, wait **2–5 minutes**, clear cache, and reopen the **exact same slot** on the same device to auto-resume the unfinished round.
- **Escalation:** `Game Providers & Technical L2` if the round remains stuck for >15 minutes or shows a verified balance discrepancy — include **User ID, Game Name, Provider, Round ID, Timestamp (UTC), Bet Amount, and Screenshot**.

---

## Live Casino Issues (Disconnection, Bet Not Accepted, Dealer Error)
- **Check in Admin:** Live provider round log (Evolution / Pragmatic Live / Playtech, etc.), Table Name, Round ID, timestamp (UTC).
- **Common Cases:**
  - **Disconnected After Bet Placed:** The round still plays out automatically on the provider's server (e.g., Roulette spin completes; in Blackjack, standard auto-stand / house disconnect policy applies). Winnings are credited automatically.
  - **"Bet Rejected / No More Bets":** Network latency caused the chip placement to arrive after the betting window closed — no stake was deducted (or any temporary hold reverses immediately).
  - **Dealer Error / Technical Table Glitch:** Live studio pit bosses review the video feed and either void/refund all stakes or re-settle the round according to official table rules.
- **Escalation:** `Game Providers & Technical L2` — MUST include **Table Name, Provider, Round ID, UTC Timestamp, Bet Amount, and Screenshot**. Provider video reviews typically take **24–72 hours**.

---

## "Games Are Rigged" / RTP & RNG Fairness De-escalation
- **Core Facts to Communicate Calmly:**
  - All slots and virtual table games are hosted directly on **licensed third-party providers' servers** and use independently audited **Random Number Generators (RNG)** (e.g., eCOGRA, iTech Labs, GLI).
  - Neither the casino nor support agents can manipulate outcomes, control individual RTP, or "flip a switch" on a player's account.
  - **RTP (Return to Player)** is a long-term statistical average calculated across **millions of spins**, not a guarantee for a single session. High-volatility slots can have long dry spells followed by large payouts.
- **Compliance Check:** If the player sounds emotionally distressed over losses, DO NOT encourage further play — offer Responsible Gaming limit tools calmly.

---

## Sportsbook Settlement Rules (Standard Reference)
- **Regular Time vs Overtime / Penalties:**
  - Standard Football/Soccer `1X2` (Match Result) markets settle on **90 minutes + injury time ONLY** — Extra Time and Penalties do NOT count unless explicitly stated (e.g., "To Qualify / Lift the Trophy").
  - Basketball / Ice Hockey `Moneyline (Incl. OT)` includes overtime; `3-Way (1X2)` settles on regulation time only.
- **Bet Builder / Accumulator (Parlay) Void Leg:**
  - If one leg is **Void** and all other legs **Win** → the void leg is recalculated at `1.00` odds and the remaining legs pay out.
  - If one leg is **Void** and another leg **Lost** → the entire bet settles as **Lost** (industry-standard rule).
- **Cash Out:**
  - Cash Out is an optional, real-time feature and is **never guaranteed**. It may be suspended during goals, red cards, VAR checks, or rapid odds shifts.
- **Postponed / Abandoned Matches (48-Hour Rule):**
  - If a match is postponed and rescheduled to start within **48 hours**, bets usually stand; if rescheduled beyond 48 hours (or canceled), selections are typically **Voided** and stakes refunded.
- **Tennis Walkover vs Retirement:**
  - **Walkover** (match never starts / 0 points played) → always **Void**.
  - **Retirement** (after play starts): Match Winner depends on sportsbook rule (1st set completed vs 1 ball served — check Sportsbook T&Cs). Set/Game Totals & Handicaps settle only if **unconditionally determined** (e.g., Over 8.5 games in Set 1 already won at 4–4 regardless of retirement).
- **Free Bet vs Risk-Free Bet:**
  - **Free Bet:** Stake is NOT returned with winnings (`Winnings = Stake × (Odds − 1)`).
  - **Risk-Free Bet:** Placed with real money; if it loses, stake is refunded as cash or bonus per promo terms.
- **Escalation:** `Sportsbook Trading` — include **Bet Slip / Ticket ID, Event Name, Market, Selection, and Official Result Source**.
