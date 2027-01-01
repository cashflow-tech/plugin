# Cashflow Plugin

Personal finance ledger for AI agents. Connect your bank accounts, then talk to your money.

## Install

### Claude Code

This repository is its own plugin marketplace. Add it, then install the plugin:

```
/plugin marketplace add cashflow-tech/plugin
/plugin install cashflow@cashflow
```

#### Updating

Auto-update is off by default for marketplaces you add. Turn it on under **Marketplaces** in `/plugin` (select `cashflow`, then **Enable auto-update**), or update by hand with `/plugin marketplace update cashflow` in a session or `claude plugin update cashflow@cashflow` in your shell. A new copy arrives only when the plugin's version changes.

### Google Antigravity

Install from GitHub with the Antigravity CLI, or open `/plugin` and choose **Install from local directory** if you cloned this repository:

```bash
agy plugin install https://github.com/cashflow-tech/plugin
```

## What you get

### MCP Tools

Seven tools connected to [cashflow.tech](https://cashflow.tech) via OAuth, plus two preview tools for some accounts:

| Tool | Purpose |
|------|---------|
| **query** | Spending summaries, time series, transaction detail, recurring bills, subscriptions, forecasts and runway, money moved between accounts, income statements, plan vs. actuals, tax prep, health checks |
| **annotate** | Categorize transactions, set parties, tag, mark transfers, detect recurring |
| **admin** | Manage categories, rules, accounts, parties, tags, plans, adjustments (off-feed expenses), bank sync, feedback |
| **files** | Find and read the household's files (statements, tax forms, receipts, scans), what's missing, statement checks, download links, bank-export imports |
| **files_write** | Upload and file documents, edit their details and links, delete, load a statement or a CSV/OFX bank export into the ledger, undo an import |
| **paycheck_plan** | Your next few paychecks: the bills each covers before the next lands, what to set aside for less frequent bills, what's left, and whether checking + savings cover what's due. An interactive card where the client can show one, JSON otherwise |
| **accounts** | Card of your connected banks with sync status and Sync / Reconnect / Disconnect / Connect buttons |
| **investments** (preview) | Balance sheet, holdings, performance, homes and cars, and debts with a snowball vs avalanche payoff comparison. Listed only for accounts in the Investments preview |
| **investments_write** (preview) | Record debts, homes and cars, and investment details. Same preview |

### Skills

| Skill | Trigger phrases |
|-------|-----------------|
| **recap** | "monthly recap", "how did I do this month", "spending summary", "quarterly review" |
| **tidy** | "tidy up", "categorize uncategorized", "clean up transactions" |
| **leaks** | "where am I leaking money", "audit my subscriptions", "anything fishy", "find hidden charges", "fees" |
| **burnrate** | "burn rate", "recurring bills", "what do I pay for", "monthly obligations" |
| **plan** | "make a plan", "annual plan", "three year plan", "budget for next year", "how am I tracking against my plan", "revise my plan" |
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

## Tool and plugin boundary

Cashflow's MCP tools ([adam-messinger/cashflow](https://github.com/adam-messinger/cashflow)) compute and remember. This plugin's skills interpret and advise. The tool side is held to Cashflow's charter in its [`docs/DESIGN.md`](https://github.com/adam-messinger/cashflow/blob/main/docs/DESIGN.md): facts, transparent arithmetic and no silent targets, rates or thresholds, and as an honest score keeper it favors no provider. Skills may hold opinions (which card to get, which framework fits), as long as they are labeled as opinions. These principles decide which side a piece of logic belongs on:

1. **Facts and arithmetic go in the tool. Judgment goes in the plugin.** Test: would two reasonable advisors get the same answer? If yes, it is a tool feature. Balances, categorized transactions, recurring bills, projected cash on a date, payoff schedules and contribution limits are facts. "Is this too much on dining," "pay down debt or invest" and "is my emergency fund big enough" are judgment.
2. **The tool has no opinions. Frameworks are lenses in the plugin.** Ramsey's baby steps, the Bogleheads flowchart, FIRE, 50/30/20 and Ramit Sethi's Conscious Spending Plan are named lenses. They all read the same neutral data, and the tool exposes the inputs each one needs (debt APRs, essential spend, savings-rate components) without encoding any of their rules.
3. **Every normative threshold is an input, and every answer says where it came from.** "How much is enough" or "too much" is passed in by the caller or saved by the household. The response echoes the value and its source. A missing setting means "not set," never a built-in default.
4. **Detection thresholds are different from normative ones.** "Is this charge statistically unusual?" (a price step, an outlier, a feed silent for days) may have a tool default, because it describes the data, not the person. It should still be echoed and overridable. "Is this a problem?" never has a tool default.
5. **Classification is the household's call. Once made, it is a fact the tool stores.** The plugin may suggest a category, an essential/discretionary tag or a rule. The tool stores it, applies it the same way every time, and records whether it is a seeded default or a household choice.
6. **State lives in the tool.** Anything the household tells an agent once belongs in the tool: a debt's APR, a card's rewards, a goal, an adopted plan, the lens they prefer. A skill that recomputes from scratch each session because nothing was saved is a bug. Where Cashflow has no place for a fact yet, skills save it in an account note and the gap goes on the tool's list.
7. **The plugin never recomputes what the tool returns.** When a skill keeps doing the same arithmetic over tool output (annualizing, converting frequencies, inferring an APR, simulating a payoff), that is a tool feature request. Plugin math stays small and one-off: a ratio or a difference of two returned figures, for framing.
8. **Dated reference facts go in the tool, with an as-of date and a source.** Poverty guidelines, contribution limits and form thresholds change every year. They are facts, not advice, and belong in one place rather than copied into skill prose (as `tax_documents` already does for 1099 thresholds).
9. **Neutral skills state facts. Verdicts appear only inside a lens the household picked.** A neutral skill says "fixed costs are 58% of take-home." Only the Conscious Spending Plan lens (`frameworks` skill) says "that's inside Sethi's 50–60% range."
10. **Guru test.** If switching from one framework to another would mean changing or deleting something, it belongs in the plugin, inside that framework's lens.

## How it works

1. First use triggers OAuth sign-in at cashflow.tech
2. Link your bank accounts via Plaid (Wells Fargo, Chase, BofA, and 12,000+ institutions)
3. Ask Claude about your finances in natural language

## Examples

- "How much did I spend on dining this month?"
- "Give me a monthly recap"
- "What are my recurring bills?"
- "Tidy up my uncategorized transactions"
- "Show me my spending by category for the last 3 months"
- "Where am I leaking money?"
- "Audit my subscriptions — what am I paying for?"
- "What's my burn rate?"
- "Snowball vs avalanche — what's the fastest way to pay off my debt?"
- "Help me set up envelope budgeting"
- "Tag my recent travel expenses"

## Links

- [cashflow.tech](https://cashflow.tech)
- [Documentation](https://cashflow.tech/docs)
- [Server discovery](https://cashflow.tech/.well-known/mcp.json)
