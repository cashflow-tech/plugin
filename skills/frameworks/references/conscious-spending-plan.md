# Conscious Spending Plan (Ramit Sethi)

From *I Will Teach You to Be Rich*. Splits **take-home pay** into four buckets:

| Bucket | Sethi's range | Cashflow fact |
|---|---|---|
| Fixed costs (rent, utilities, debt payments, insurance, groceries) | 50–60% | `recurring.totals.monthly_expenses` (+ `monthly_financing`); add essential variable spend from the `category_tag` split if the user counts groceries here |
| Investments (retirement and long-term) | 10% | Transfers to investment accounts in `flows`; payroll 401k contributions are invisible, so ask |
| Savings (goals, sinking funds) | 5–10% | Transfers to savings accounts in `flows`; accounts tagged `savings-goal` or `emergency-fund` |
| Guilt-free spending | 20–35% | What's left after the other three |

Denominator: `paychecks.totals.monthly_avg`. If `irregular_income_90d` is material, say the shares are against regular pay only.

Sethi treats the ranges as a starting point, not a test: the plan is about spending extravagantly on what you love and cutting mercilessly on what you don't. Present the shares, say where each sits against his range, and let the user decide what to change. For the account setup behind the buckets, use the `enveloping` skill.
