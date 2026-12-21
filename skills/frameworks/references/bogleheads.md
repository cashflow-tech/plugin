# Bogleheads investing order

From the Bogleheads wiki page [Prioritizing investments](https://www.bogleheads.org/wiki/Prioritizing_investments), which lays out where the next dollar should go. Its rate cutoffs for high- and moderate-interest debt change over time, so fetch the page for the current ones, quote them with the date you read it, and link it. In outline:

1. A budget and a small emergency fund.
2. Contribute enough to an employer plan to get the full match.
3. Pay off high-interest debt.
4. Build the full emergency fund.
5. Fund tax-advantaged accounts (IRA, HSA where eligible, the rest of the employer plan).
6. Pay down moderate-interest debt, then invest in taxable accounts.

Cashflow facts: liquid cash and coverage from `targets.buffer`; the emergency fund is the accounts tagged `emergency-fund` (if none is, ask which account it is and offer `admin { "entity": "account", "action": "add_tag", "id", "tag": "emergency-fund" }`); debt APRs from the `debt` inventory; investment transfers from the summary's `investments`.

What Cashflow can't see: the employer match, payroll contributions, HSA eligibility, and annual contribution limits. Ask for the first three. For limits, give the year's figure from the IRS and say which year it is for.

Cashflow reports investments as they stand. It doesn't recommend funds or allocations. If the user asks what to buy, the Bogleheads answer is low-cost, broad index funds. Say that's the Bogleheads view, and that the choice is theirs.
