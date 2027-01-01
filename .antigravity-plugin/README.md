# Cashflow

Keep track of your day-to-day money with [cashflow.tech](https://cashflow.tech). Connect your bank accounts once, then ask about spending, recurring bills, upcoming paychecks, tax documents, and investments, and keep transactions organized through MCP with OAuth sign-in.

## Setup

1. Install the plugin in Antigravity:

   ```bash
   agy plugin install https://github.com/cashflow-tech/plugin
   ```

2. Sign in with Google when Antigravity connects to the `cashflow` MCP server (or run `/mcp` in the Antigravity CLI).
3. Link your bank accounts via Plaid at [cashflow.tech/accounts](https://cashflow.tech/accounts) or by running the `accounts` tool.

Cashflow only reads your signed-in household's records and never moves money or sees your bank password.

## Included MCP Tools

| Tool | Purpose |
|------|---------|
| **query** | Spending summaries, category breakdowns, monthly trends, transaction detail, recurring bills, subscriptions, forecasts, money moved between accounts, income statements, plan vs. actuals, tax prep, and data health checks |
| **annotate** | Categorize transactions, set merchants, tag, split, mark transfers, ignore noise, and detect recurring charges |
| **admin** | Manage categories, rules, accounts, parties, tags, plans, adjustments (off-feed expenses), bank sync, feedback |
| **files** | Search and read filed statements, tax forms, K-1s, receipts, and bank-export imports; check missing months or forms; get download links |
| **files_write** | Upload and file documents, update details and links, record scan transcriptions, load statements or CSV/OFX exports, and undo imports |
| **investments** (preview) | Balance sheet, holdings, performance, homes and cars, and debts with a snowball vs avalanche payoff comparison. Listed only for accounts in the Investments preview |
| **investments_write** (preview) | Record debts, homes and cars, and investment details. Same preview |
| **paycheck_plan** | Upcoming paychecks, bills covered before the next paycheck, set-asides for infrequent bills, and checking/savings coverage |
| **accounts** | Connected bank status with Sync, Reconnect, Disconnect, and Connect actions |

## Included Skills

Skills load automatically when your question matches, or explicitly via `/<skill-name>`:

| Skill | Trigger phrases |
|-------|-----------------|
| **recap** | "monthly recap", "how did I do this month", "spending summary", "quarterly review" |
| **tidy** | "tidy up", "categorize uncategorized", "clean up transactions" |
| **leaks** | "where am I leaking money", "audit my subscriptions", "find hidden charges", "fees" |
| **burnrate** | "burn rate", "recurring bills", "what do I pay for", "fixed costs" |
| **plan** | "make a plan", "annual plan", "budget for next year", "how am I tracking against my plan", "revise my plan" |
| **enveloping** | "envelope budgeting", "paycheck splitting", "separate bills from spending", "what's safe to spend" |
| **drift** | "lifestyle inflation", "lifestyle creep", "am I drifting", "did the raise help", "am I getting ahead" |
| **debt** | "pay off debt", "snowball vs avalanche", "when will I be debt free", "how much is my debt costing me" |
| **cards** | "optimize credit cards", "card rewards", "which card should I use" |
| **trips** | "tag travel", "organize trips", "trip tagging" |
| **taxes** | "tax season", "what tax forms am I missing", "tax packet", "what does my accountant need" |
| **insurance** | "what insurance do I have", "list my policies", "when does my car insurance renew", "did my premium go up" |
| **benefits** | "am I missing any benefits", "do I qualify for SNAP", "money is tight" |
| **frameworks** | "what would Ramsey say", "50/30/20", "conscious spending plan", "what's my FI number", "which baby step am I on" |
| **setup** | First-time onboarding and account setup |

## Starter Prompts

- "What needs my attention in Cashflow today?"
- "How much did I spend on restaurants and groceries last month?"
- "Audit my subscriptions — what am I paying for?"

## Links

- [cashflow.tech](https://cashflow.tech)
- [Documentation](https://cashflow.tech/docs)
- [Privacy Policy](https://cashflow.tech/privacy)
