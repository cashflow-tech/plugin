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
- **Remembering the choice.** Cashflow can't store the household's chosen framework yet. Use the one the user named in this conversation, and ask again in a new one.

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

- `query { "paychecks": true }`: take-home pay (`totals.monthly_avg`), cadence, and `irregular_income_90d`
- `query { "recurring": true }`: regular bills normalized to a month (`totals.monthly_expenses`, plus `monthly_financing` for loan principal)
- `query { "period": "trailing_12m", "include": ["targets", "fi"] }`: `sources_uses.ratios.savings_rate`; `targets.buffer.coverage` (months of all, essential and regular spending that liquid cash covers, per account too); `fi.annual_spend`
- `query { "by": ["category_tag"], "type": "expense", "period": "trailing_12m" }`: spending split essential / discretionary / untagged by the household's own category tags (some may be Cashflow's starting tags; check with the user)
- `query { "flows": true, "period": "trailing_12m" }`: money moved to savings and investment accounts
- Debts: the `debt` skill's inventory (with `investments { "liabilities": {} }` when that tool is listed)
