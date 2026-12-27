# Baby steps (Dave Ramsey)

An ordered list. Work out which step the household is on, then show the facts for that step.

1. **$1,000 starter emergency fund.** Liquid cash from `targets.buffer.liquid`.
2. **Pay off all debt except the house, smallest balance first (debt snowball).** Use the `debt` skill's inventory and its snowball order. Ramsey says to keep only the starter fund while doing this.
3. **Three to six months of expenses in a fully funded emergency fund.** Ramsey means essential expenses, so quote `targets.buffer.coverage.essential.months` as his measure and show `all.months` next to it. When they straddle three months, say both and let the user judge.
4. **Invest 15% of household income for retirement.** Ramsey means gross household income. Bank feeds show take-home and miss payroll 401k contributions, so ask the user for gross pay and what they contribute.
5. **Save for the children's college.** Money going to a 529: the `529 Plan` (spending) and `529 Plan Transfer` (investment) categories, or a flow to the 529 account. Show the 529 balances too (from the account list, or `investments { "balance_sheet": {} }` when the `investments` tool is listed), since a funded plan can need little new money.
6. **Pay off the home early.** The mortgage from the `debt` inventory. If none shows, the home may be paid off, its mortgage may not be connected, or they may rent. When the `investments` tool is listed, check `investments { "assets": {} }` for a home with `linked_debt` of zero. Either way, ask before calling step 6 done.
7. **Build wealth and give.** Giving from the `Giving` category group.

Ramsey's view, stated as his: no credit cards, cash or debit for spending, and the snowball over the avalanche because momentum keeps people going. When the user is weighing snowball against avalanche, give the interest difference from the `debt` skill too, and say most rate-focused writers prefer the avalanche.
