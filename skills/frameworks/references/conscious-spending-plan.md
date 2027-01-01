# Conscious Spending Plan (Ramit Sethi)

From *I Will Teach You to Be Rich*. Splits **take-home pay** into four buckets:

| Bucket | Sethi's range | Cashflow fact |
|---|---|---|
| Fixed costs (rent, utilities, debt payments, insurance, groceries) | 50–60% | `subscriptions.total.monthly` (+ loan principal from `recurring.totals.monthly_financing`); add essential variable spend from the `category_tag` split if the user counts groceries here |
| Investments (retirement and long-term) | 10% (Sethi's book) | The summary's `investments`, or `Brokerage Transfer` grouped by party (see the shared reads); payroll 401k contributions are invisible, so ask |
| Savings (goals, sinking funds) | 5–10% | Net change on accounts tagged `savings-goal` or `emergency-fund` from `account_summary`; if no account carries those tags, use accounts with `type: "savings"` and offer to tag them |
| Guilt-free spending | 20–35% | What's left after the other three |

Denominator: take-home pay, picked as the frameworks skill's "Pick the right income figure" says. Shares against `paychecks.totals.monthly_avg` alone are only right when income is regular.

Sethi treats the ranges as a starting point, not a test: the plan is about spending extravagantly on what you love and cutting mercilessly on what you don't. Present the shares, say where each sits against his range, and let the user decide what to change. For the account setup behind the buckets, use the `enveloping` skill.
