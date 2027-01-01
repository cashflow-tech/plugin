---
name: burnrate
description: Calculate total recurring financial obligations, break them down by category, and flag changes. Triggered by "burn rate", "monthly burn", "recurring bills", "subscriptions", "what do I pay for", "fixed costs", "how much are my bills", "monthly obligations", "what are my recurring charges". Use this skill whenever the user asks about their recurring spending, fixed costs, or wants to understand their baseline monthly obligations.
---

# Monthly Burn Rate

Calculate total recurring obligations and break them down by category.

## Why this matters

Burn rate is the floor — the minimum you spend each month before any discretionary purchases. Understanding this number is the foundation of cash management: it tells you how much runway you have, whether your fixed costs are creeping up, and where the non-negotiable money goes. A $50/month subscription increase is invisible in a monthly recap but adds up to $600/year.

## Arguments

`$ARGUMENTS` can specify a focus area (e.g., "subscriptions only", "bills only"). Defaults to showing all recurring obligations, with what changed recently.

## Workflow

1. **Fetch recurring series and the repeating-charges review.** Call the `query` MCP tool twice, in one batch:
   ```json
   { "recurring": true }
   { "subscriptions": true }
   ```

2. **Fetch forecast.** Get the next 30 days of expected charges:
   ```json
   { "forecast": true, "forecast_days": 30, "forecast_scope": "household" }
   ```
   Without `forecast_scope: "household"`, a household that tags a bill-pay account `bills` gets a forecast of only that account, and bills paid from anywhere else are left out.

3. **Fetch take-home for % framing.** Pull paychecks so you can express burn as a share of income:
   ```json
   { "paychecks": true }
   ```

4. **Compute the burn rate.** Use `subscriptions.total.monthly`, the sum of every live repeating charge (bills included), already normalized to a month. Then add loan principal, which that list leaves out: `recurring.totals.monthly_financing` is signed, so a negative figure is loan payments going out, and you add its size. If it's missing, there are no regular loan payments to add. If it is positive, more is being borrowed than repaid: leave it out and say so.
   - Don't use `recurring.totals.monthly_expenses` as the burn. It subtracts repeating money in that is filed under a spending category (a roommate's share of the rent, a regular refund), so it can come out too low or even negative. If it is well below the total above, mention what comes back in as its own line.
   - Take out a `Credit Card Bill` item that pays a card connected here, since that card's own charges are already counted. Keep it when the card isn't connected, and say it covers whatever was bought on that card.
   - Don't re-sum the `series` list, which also lists series that stopped charging.
   - Present the **total monthly burn** as a single headline number
   - **Frame as % of take-home**: divide total monthly burn by `paychecks.totals.monthly_avg` and present as "$X/mo = Y% of your take-home." State it as a fact; don't grade it. Whether that share is high depends on the framework (the Conscious Spending Plan, 50/30/20 and others draw the line differently), so only compare it against a range when the user asks for one or has said which framework they follow, using the `frameworks` skill. **Skip the % line entirely** if `paychecks.totals.monthly_avg` is missing, near zero, or `irregular_income_90d` is large relative to it (variable income makes the ratio meaningless).

5. **Classify obligations.** `{ "subscriptions": true }` lists every live repeating charge (`scope: "repeating_charges"`), rent and utilities included. Cashflow doesn't decide which ones are subscriptions, so **never present `subscriptions.total` as the subscription total**. Sort the items in `categories` and `traps` yourself:
   - **Subscriptions** (could cancel tomorrow): anything tagged `subscription` or `trial-trap`, plus untagged items that are plainly cancelable services (streaming, music, software, news, gym, memberships, apps). Sum each item's `monthly`, counting an item once.
   - **Fixed obligations** (rent/mortgage, HOA, utilities, internet and phone, insurance, loan and car payments, taxes, tuition, childcare), plus the loan principal from step 4
   - **Other repeating spending**: what's left of the burn (a grocery box, donations, a regular haircut). Omit it when there is none.
   - Present each group's total and percentage of burn. Say the split is your reading, and name any item you weren't sure about. When `subscription_labels` is `"user_labeled"`, `labeled_subscriptions` is the total of only what the household tagged. Untagged items may still be subscriptions, so don't treat it as complete.
   - If the user confirms or corrects an item, offer to save it with `admin { entity: "recurring_series", action: "add_tag" | "remove_tag", id, tag: "subscription" }` so the next review starts from their labels.

6. **Break down by category group.** Within each classification, show each group's contribution:
   - Group name → monthly total → % of burn → item count
   - Sort by monthly total descending

7. **Flag notable items:**
   - Largest single recurring charge
   - Charges whose price changed: `price { was, now, since }` on `subscriptions` items
   - Charges that stopped: `subscriptions.stopped`
   - Possible new ones: `subscriptions.looks_new` (charges detection hasn't confirmed yet)
   - These three cover bills as well as subscriptions; call each what it is
   - Paid twice (`subscriptions.twice`) and competing services (`subscriptions.overlap`) — ask, don't tell them to cancel

8. **Upcoming charges.** From the forecast, list the next 5 charges due with dates and amounts.

9. **What changed.** `recurring` has no prior-period comparison (it ignores `compare`), so build this from the `subscriptions` answer you already have:
   - Price changes: `price.now − price.was` for each item, with the date in `price.since`
   - Stopped charges (`stopped`) and possible new ones (`looks_new`), with their amounts
   - List them with dates. Don't add them into one "burn went up $X" figure: they happened at different times, and `looks_new` items aren't confirmed yet. Skip this step when there is nothing to list.

## Burn-specific notes

Distinguish between fixed bills the user can't easily change (rent, mortgage, insurance, utilities) and discretionary subscriptions they could cancel — that distinction is the most useful thing this skill produces. Make the numbers clear; let the user decide what to cut. Lead with the headline burn number, then the breakdown. (General voice guidance lives in the system prompt.)

To turn these baseline obligations and irregular annual bills into a full-year spending and savings plan with monthly set-asides and guardrails, run `/plan` (`admin { "entity": "plan", "action": "propose" }`).
