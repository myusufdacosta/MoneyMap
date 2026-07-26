# MoneyMap

A personal finance and debt-tracking platform built for the South African market, with a multi-tenant advisor/client system so financial advisors can support their clients directly inside the app.

## What it does

- Tracks income, expenses, debt, and savings goals with a clear financial health score
- Scans receipts and bank statements using AI (Claude Haiku) to auto-categorize spending
- Detects recurring debit orders automatically using AI plus local merchant-keyword matching
- Lets advisors link to client accounts (read-only) to review financial health, debt, and goals — with proper access control so unlinked clients can't be discovered
- Full password reset flow via email (Resend)

## Why I built it

Most budgeting apps are generic and built for US/UK banking patterns. MoneyMap is built specifically around how South Africans get paid, spend, and get into debt — including detecting local subscription services and debit order patterns that generic categorizers miss entirely.

## Tech stack

- **Backend:** FastAPI, PostgreSQL, deployed on Render
- **Frontend:** React, Vite, Tailwind CSS, deployed on Vercel
- **AI:** Anthropic Claude Haiku — receipt/statement scanning and categorization
- **Auth:** Custom auth with secure password reset (Resend for email delivery)

## Key features under the hood

- **Multi-tenant advisor system** — advisors generate invite codes, clients redeem them, and advisor access is fully scoped and permission-gated (404, not 403, on unauthorized access to avoid leaking account existence)
- **AI receipt scanner** — parses bank statement screenshots into categorized transactions, with automatic recurring/debit-order detection
- **Health score system** — a single, understandable score summarizing someone's financial position, with month-over-month tracking
- **Bottom-nav mobile-first redesign** — rebuilt from a 9-tab horizontal scroll into a clean bottom navigation with contextual sub-tabs

## Status

Actively developed. Core advisor/client system and AI scanning are fully tested end-to-end.

---

Built by [Yusuf Da Costa](https://github.com/myusufdacosta) — open to freelance and contract work.

## Screenshots

### Dashboard and health score
![MoneyMap dashboard](Screenshots/moneymap-dashboard.png)

### AI receipt scanner
![AI receipt scanner](Screenshots/moneymap-receipt-scanner.png)

### Debt and loan tracking
![Debt tracking](Screenshots/moneymap-debt-tracking.png)
