---
name: frameworks
description: Look at the household's money through a named personal-finance framework such as Ramit Sethi's Conscious Spending Plan, 50/30/20, Dave Ramsey's baby steps, the Bogleheads investing order, or FIRE, using Cashflow's neutral facts. Use when the user names a framework or its author, asks "what would Ramsey say", "am I on track for FIRE", "how does my spending fit 50/30/20", "what's my FI number", "which baby step am I on", or asks another skill for a target that only a framework sets (a savings rate, a fixed-costs range, an emergency-fund size).
---

# Frameworks

Cashflow's tools hold facts and do arithmetic. They have no opinion on how much is enough. Personal-finance frameworks do have opinions, and they disagree. This skill applies one framework at a time, as a **lens** over the same facts, and says whose view it is.

The boundary these lenses follow is in the plugin README under **Tool and plugin boundary**.

## Rules for every lens

- **Name the framework every time you use one of its numbers.** "Sethi's Conscious Spending Plan puts fixed costs at 50–60% of take-home", never "fixed costs should be under 60%."
- **One lens at a time, chosen by the user.** If the user hasn't said which framework they follow, ask, or show two side by side when they disagree on the question asked (for example, snowball for Ramsey, avalanche for most rate-focused writers). Don't pick one for them.
- **Take facts from Cashflow, not from your own math.** Each lens below lists the reads it needs. Your own arithmetic is limited to comparing a returned figure with the framework's number (a ratio or a difference). If a lens needs a fact Cashflow doesn't have, ask the user or say it's missing. Don't estimate it from scratch.
- **Say what Cashflow can't see.** Bank feeds show take-home pay, not gross pay, and they miss payroll deductions (401k, HSA, employer match). Any lens that works from gross income or retirement contributions needs those from the user. Say so instead of guessing.
- **Pass a framework's target to the tool as an input.** When a lens sets a savings rate for the annual plan, pass it as `admin { "entity": "plan", "action": "propose", "propose_options": { "target_savings_rate_pct": <n> } }` and say it came from that framework.
- **Remembering the choice.** Cashflow has no setting for the household's chosen framework yet. Following README principle 6, save it with the user's OK on the note of their main checking account (`admin { "entity": "account", "action": "set_note", "id", "note" }`), as a line like `Framework (user, YYYY-MM-DD): FIRE, 4% withdrawal rate`. `set_note` replaces the whole note, so keep the lines already there. Read it back from `admin { "entity": "account", "action": "list" }` next time.
- **Pick the right income figure.** `paychecks.totals.monthly_avg` is regular pay only. When `irregular_income_90d` is material (bonuses, equity, business income), it can be a small fraction of real take-home pay, and shares against it come out absurd (fixed costs at 180%). Use the summary's `income` for the same period, once as is and once with `view: "adjusted"` if the household has saved reporting adjustments, or the adopted plan's income items. Say which figure you used.
- **Treat both sides of a share alike.** `exclude_tag: ["one-time"]` drops whatever carries the tag, and households often tag one-off income but not the lumpy spending it paid for. The income then falls out while the spending stays, and the savings rate can come out far too low, even negative. Before quoting a rate from that read, check what the tag covers on each side (`query { "by": ["category"], "tag": "one-time", "type": "pnl", "period": "trailing_12m" }`). If it's lopsided, quote the full figures, or name the matching one-off expenses and take out both.
- **Check the caveats before quoting a share.** Read the summary's `warnings` (and `param_warnings`) first. There are two different savings rates: `sources_uses.ratios.savings_rate` in the summary (all income and spending) and `recurring.monthly_sources_uses.ratios.savings_rate` (regular items only, which can count an investment draw as a source). Quote the summary's and name it. If an annual plan is adopted, show the summary's `plan.pace_pct` next to the lens's figures.

## The lenses

Read the one reference file you need:

| Framework | File | Built around |
|---|---|---|
| Conscious Spending Plan (Ramit Sethi) | `references/conscious-spending-plan.md` | Shares of take-home: fixed costs, investments, savings, guilt-free spending |
| 50/30/20 (Elizabeth Warren and Amelia Warren Tyagi) | `references/50-30-20.md` | Shares of after-tax income: needs, wants, savings and debt repayment |
| Baby steps (Dave Ramsey) | `references/ramsey-baby-steps.md` | An ordered list: starter fund, debt snowball, full emergency fund, retirement |
| Bogleheads investing order | `references/bogleheads.md` | Where the next dollar goes: emergency fund, match, high-rate debt, tax-advantaged accounts |
| FIRE (financial independence, retire early) | `references/fire.md` | Savings rate and a multiple of annual spending |

## Shared Cashflow reads

Most lenses draw on the same facts. Batch the ones you need in one turn:

- `query { "paychecks": true }`: regular take-home pay (`totals.monthly_avg`), cadence, and `irregular_income_90d` (see "Pick the right income figure")
- `query { "period": "trailing_12m" }` (add `"view": "adjusted"` for a second read with the household's saved adjustments; see "Treat both sides of a share alike" before using `"exclude_tag": ["one-time"]`): `income`, `expenses`, `investments`, `bank_accounts_change`, `warnings`, and `plan.pace_pct` when a plan is adopted
- `query { "subscriptions": true }`: every live repeating charge, bills included, normalized to a month (`total.monthly`)
- `query { "recurring": true }`: loan principal (`totals.monthly_financing`, signed: negative is payments going out, so add its size). Don't use `totals.monthly_expenses` for regular bills: it subtracts repeating money in filed under a spending category
- `query { "period": "trailing_12m", "include": ["targets", "fi"] }`: `sources_uses.ratios.savings_rate`; `targets.buffer.coverage` (months of all, essential and regular spending that liquid cash covers, per account too); `fi.annual_spend`
- `query { "by": ["category_tag"], "type": "expense", "period": "trailing_12m" }`: spending split essential / discretionary / untagged by the household's own category tags (some may be Cashflow's starting tags; check with the user)
- Money set aside: the summary's `investments` (net to and from investment accounts) and `bank_accounts_change` (checking, savings and cash). For investment transfers by destination, `query { "category": "Brokerage Transfer", "by": ["party"], "period": "trailing_12m" }`. `query { "flows": true }` is a matrix of transfers between the household's own accounts, matched partly by name; it is not a savings total, and it can mislabel a brokerage leg as a move between checking accounts. Use it only to see which accounts feed which.
- Debts: the `debt` skill's inventory (with `investments { "liabilities": {} }` when that tool is listed; its `income_share` gives monthly housing and debt payments as a share of take-home pay, and `compare` sets loan offers side by side using terms the user supplies)
