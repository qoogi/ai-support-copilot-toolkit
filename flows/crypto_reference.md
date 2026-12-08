<!-- tag: Crypto Reference -->
# Crypto Support Quick Reference

## 1. Core Blockchain Concepts for L1 Agents
- **TxID / TxHash:** Unique cryptographic identifier of a blockchain transfer. Always request this first for any deposit or withdrawal inquiry.
- **Confirmations:** Number of blocks mined on top of a transaction. Deposits remain `Pending` until the network reaches the platform's required confirmation count.
- **Gas / Network Fee:** Fee paid to blockchain validators/miners (not the platform). Low gas on BTC/ETH can leave transfers stuck in the mempool for hours.
- **Memo / Destination Tag / Comment:** Required numeric/text identifier for shared wallets (**XRP, TON, XLM, EOS**). Omitting it prevents automatic crediting.
- **EVM `0x...` Trap:** Ethereum (ERC-20), BNB Smart Chain (BEP-20), Polygon, Arbitrum, Optimism, and Base all share identical `0x...` addresses — always confirm the exact network on the sender's receipt!

## 2. Common Networks & Typical Confirmation Times
- **TRC-20 (TRON):** `T...` (34 chars) — ~1–3 minutes, no Memo. Explorer: `tronscan.org`.
- **BEP-20 (BSC):** `0x...` (42 chars) — ~1–3 minutes, no Memo. Explorer: `bscscan.com`.
- **ERC-20 (Ethereum):** `0x...` (42 chars) — ~3–10 minutes, no Memo. Explorer: `etherscan.io`.
- **Bitcoin (BTC):** `1...`, `3...`, `bc1...` — ~10–60+ minutes depending on fee. Explorer: `mempool.space`.
- **Solana (SOL):** 32–44 Base58 chars — <1 minute, no Memo. Explorer: `solscan.io`.
- **TON:** `EQ...` / `UQ...` — ~1–2 minutes, **Memo/Comment REQUIRED**. Explorer: `tonviewer.com`.
- **XRP:** `r...` — <1 minute, **Destination Tag REQUIRED**. Explorer: `xrpscan.com`.
