---
name: plan
description: Draft, shape, review, revise, or check the household's financial plan, for one year or several. Triggered by "make a plan", "annual plan", "three year plan", "multi-year plan", "plan the next few years", "quarterly budget", "budget for next year", "spending plan", "set spending limits", "how am I tracking against my plan", "revise my plan", "roll forward last year's plan", "can we afford", and `/plan`. Use whenever the user wants an annual spending and savings plan, wants to carry a plan forward several years, wants to preview or update an existing plan, or asks how they are pacing this year.
---

# Annual Financial Plan

Turn last year's actuals into one clear plan for the year — what's coming in, what big annual bills are already spoken for, one everyday spending base adjusted for seasonal shape, and guardrails on top categories — then check pace against it all year without tracking receipts category by category.

## Why this works better than a spreadsheet budget

Category-by-category monthly budgets break the month car insurance renews or a summer trip hits. Cashflow splits the year into three plain pieces:

1. **Expected income** (salary, bonuses, side income).
2. **Planned annual events** (property tax, annual insurance, quarterly estimated taxes, planned trips, home projects — each with a monthly set-aside so big bills don't sting).
3. **One everyday base** for everything else, shaped by your household's actual seasonal spending curve, plus **spending limits** on your top 5 groups.

Never draft a plan from a blank page. Always start from `propose`, review the draft together, preview changes with `dry_run: true`, and save only when the user confirms.

## Arguments

`$ARGUMENTS` can specify a year ("2027", "this year", "next year"), a goal ("aim for 25% savings rate", "trim spending 10%"), or a status check ("how am I pacing?").

## Workflow

### Step 1: Pick the right year and check what already exists

Call `admin { "entity": "plan", "action": "list" }`.

- **Explicit year in request:** use that year.
- **No year specified (creating or drafting):**
  - **January–September** and there is **no plan for the current year**: draft the **current year** (pass `year: <current year>` explicitly, since `propose` defaults to next year).
  - **October–December**, or a current-year plan **already exists**: draft **next year** (`year: <current year + 1>`).
- **Checking pace / revising an existing year:** jump to Step 4 (revisions) or Step 5 (`plan_status`).
- **Several years ("three year plan"):** settle the first year through the Step 3 dry run, then see "Carry the plan forward several years".

- **The target year already has a plan:** `propose` still returns a fresh draft, with `existing_plan` naming the saved one. Don't present the draft as a new plan. Read the saved plan (`get`), show how the two differ, and ask whether they want to keep it, revise it (Step 4) or replace it. Saving over it needs a `reason`.

### Step 2: Draft from actuals with `propose`

Never build a plan document by hand from scratch. Call:

```json
{ "entity": "plan", "action": "propose", "year": 2027 }
```

If a plan exists for `year - 1`, `propose` automatically rolls it forward without letting an in-progress Q4 salary or upcoming late-year event drop below last year's expectation, while re-estimating finished years and early-year completed events from actuals, shifting dates forward one year, dropping last year's year-specific `-YYYY` tag events, and flagging any newly detected recurring streams in `basis.unclaimed_new_series`. Pass `propose_options: { "from_scratch": true }` only if the user explicitly asks to rebuild from trailing actuals instead of carrying the prior plan.

**If it answers `Not enough spending history to draft a plan`**, stop there: say what's missing (usually a newly connected bank), and offer to come back once there's more history. Don't build a plan by hand to fill the gap.

Read the sections returned:
1. **Is the income complete?** Check this before quoting any total. `propose` plans only the regular paychecks it detected, so a household paid irregularly, or by a route Cashflow didn't recognize as a paycheck, gets a draft with little or no income and a deficit that isn't real.
   - **Rolled-forward draft** (`basis.from_plan` is present): the income items come from last year's plan, re-estimated, and `basis` has neither `trailing_income` nor `unmodeled_income_categories`. Read what actually came in with `query { "by": ["category"], "type": "income", "start": "<window start>", "end": "<window end>" }` (dates from `basis.window`) and compare its `total` with `preview.totals.planned_income`. A gap can be income the old plan never had, or a one-time deposit that won't repeat: `by: ["party"]` shows which. Use these categories in the steps below; `admin { "entity": "category", "action": "list" }` gives each one's `category_id`.
   - **Any other draft:** compare `preview.totals.planned_income` with `basis.trailing_income`, what came in over `basis.window` apart from deposits tagged `one-time`. If `trailing_income` is missing too, no income was seen at all: ask what they expect. When `basis.unmodeled_income_categories` is present, income is missing: it names up to three categories and what each brought in.
   - Show both figures and ask, category by category, what they expect this year. Some of it repeats (salary, benefits, self-employment). Some may not (a tax refund, a gift, a one-time deposit under `Other Income`), and a wage advance is borrowed money, not income. Don't assume all of it comes back.
   - Add each amount they confirm to `document.income` as `{ "name", "amount", "match": { "category_id": "<category_id from the list>" } }`. Put it after the paychecks already in the list: when two items match a deposit equally well, the earlier one counts it. `amount` is for the whole year: when `basis.coverage` is present the history is shorter than a year, so ask for a yearly figure.
   - Then work out planned income, what's left and the savings rate again yourself from the edited document: expected income minus `base.annual` minus the events' estimates. The dry run in Step 3 shows how each item matches, not these totals. Until the income is settled, don't quote `planned_net` or `savings_rate_pct`, don't call the plan a deficit, and don't use `target_savings_rate_pct`, which sizes the base from the income in the draft.
2. **`preview.totals` & `preview.frameworks`:**
   - The 3-number equation: `planned_income`, `planned_base` + `planned_events` = `planned_expenses`, `planned_net`, and `savings_rate_pct`. Despite its name, `frameworks.savings_rate.current_pct` is the draft's own rate, not what the household saves now. For that, read `sources_uses.ratios.savings_rate` from `query { "start": "<window start>", "end": "<window end>" }`, and say so if a one-time deposit lifted it. `decumulation: true` means they're living off investments, so a negative rate is expected. Cashflow sets no target savings rate: if the user wants one, ask for it, or take it from the framework they follow (`frameworks` skill), and pass it as `target_savings_rate_pct`.
   - **`frameworks.income_shape`:** `steady`, `variable`, `lumpy` or `unknown`, from how much monthly income has varied. A description of the history, not advice.
   - **`frameworks.annual_bills`:** each big irregular bill's annual estimate and exact `monthly_set_aside` (and `per_paycheck_set_aside` when a primary paycheck schedule exists).
   - **`preview.seasonal.by_month`:** the 12-month projected cash spending curve.
3. **`basis.coverage`:** when the household has 3–11 complete active months (`annualized: true`), tell the user what months backed the annualized base. When `reliability: "low"` (<3 complete active months), warn clearly that history is still thin so numbers were not annualized.
4. **Things to confirm in `basis`** (a field is left out when there's nothing to report):
   - `unlinked_insurance_renewals`: direct-billed non-monthly policies on file not yet seen in bank series — offer to include them as events.
   - `candidate_tag_events`: tagged trailing spending (`japan-2026`, `kitchen-remodel`, etc.) — ask whether any recur or belong as upcoming events. **Whatever stays unclaimed is counted in the everyday base.** A household that tags many trips and projects can have a base inflated by a year of them, so add the candidates up, and say how much of the proposed base they are. Compare them with the events in last year's or the saved plan to see which ones the household planned separately before.
   - **Rolled-forward drafts** (`from_plan` is present) don't return `candidate_tag_events`. The same spending shows up in two other places, so read both:
     - `carried_event_overlap`: base spending that events already in the draft would claim if it happened again, as a total and per event. It is not counted twice: each event's `estimate` leaves this spending out, so the draft's total is right but the split is not, and next year the event would run over while the base ran under. For each event listed, show its `estimate` beside its `annual_before_options` and ask what they expect to spend next year. To expect the same again, move the amount: lower `base.annual` by it and raise that event's `estimate` by it, which leaves the total unchanged. To expect less, lower the base by the full amount and raise the estimate only to what they expect. Never lower the base without settling the estimate, or the plan drops spending they may repeat. Make the edits in the document before the Step 3 dry run. If you proposed with `target_savings_rate_pct`, the target sets the base, so treat these amounts as history only.
     - `notes` lines starting `Dropped "<name>"`: last year's one-time trips and projects, whose spending stays in the base. Size them with one read, `query { "tag_report": true, "type": "expense", "start": "<window start>", "end": "<window end>", "limit": 200 }` (dates from `basis.window`). Leave out whatever the overlap events match, so you see only what stays in the base after the move: for an event matched on a category group, add `"exclude_group": "<its group_name in preview.resolved.events>"`. Ask which of the larger ones won't recur. Don't add tag totals together, since tags can share charges.
   - `suggested_tax_items`: dated tax payments currently inside the base. Offer to make them events by re-running with `propose_options: { "apply_tax_items": [{ "name": "<name from the list>" }] }`, which takes them out of the base so nothing is counted twice. Look at each item's `paid` dates and `may_relate` first: a bill paid late, in January, can put two years' property tax in one list. If a payment was a late bill for an earlier year, or nothing will be due, apply that item with `"estimate": 0`. Leaving it out of `apply_tax_items` keeps the payment in the everyday base.
   - `unclaimed_new_series`: recurring paychecks or bills detected since last year's plan.
   - `notes`: disclosure of any `one-time` / reimbursable amounts stripped, unbindable annual bills, or filtered minor interest.

Present a concise, scannable draft first (don't dump raw JSON or party UUIDs — use `preview.resolved` names), then offer clear shaping choices:
- **Hold the line** on last year's run rate (accept draft + limits as-is).
- **Target a savings rate:** re-run with `propose_options: { "target_savings_rate_pct": 25 }` (or the user's target %).
- **Adjust everyday base:** re-run with `propose_options: { "base_adjustment_pct": -10 }` (trim or add cushion).
- **Lift quarterly bills into events:** re-run with `propose_options: { "include_quarterly_events": true }`.
- **Add / edit known changes:** upcoming trips, tuition, home projects, expected raises/bonuses, or unlinked insurance renewals.
- **Split a budget by quarter or month, carry the plan forward several years, or date fund calls:** see "Optional parts of a draft" below.

### Optional parts of a draft

Use these only when the user asks or the household's data calls for it. In all of them, never supply a rate, date or amount yourself: ask. In the reply, label every assumed figure as an assumption and say who supplied it.

#### Split a budget by quarter or month

Add one event per period, each with its own `name`, `estimate`, `start` and `end`, and a `match` on the same group, category or tag. Ask for each period's amount.

For example: `{ "name": "Kids activities Q1", "estimate": <amount>, "match": { "tag": "kids-activities" }, "start": "2027-01-01", "end": "2027-03-31" }`.

- For a tag, use `match: { "tag": ... }`, not `tag` on the event. Dates on an event with a direct `tag` don't limit which charges it counts.
- Take the same spending out of `base.annual`, or it is planned twice.
- An overlap warning in the dry run means two events share dates and could claim the same charge. Check the dates.
- In `plan_status`, what's left of an event goes in the month its window ends. The cash forecast goes further: it treats an event with `match`, `start` and `end` and a window of about six months or less as one dated bill, takes that spending out of the everyday average, and normally puts what's left on the `end` date. So a quarter of everyday spending shows up as one lump on the last day. Monthly periods keep the lumps small. Tell the user before they read a low point in the forecast as real.

#### Carry the plan forward several years

1. Start from the first year's plan: the saved one (`admin { "entity": "plan", "action": "get", "year": <year> }`) or the draft you just settled. List every income item, funding item and event, `$0` events included, plus everyday spending.
2. Ask, for each one, whether it continues, when it ends, and how much it changes each year. Group the questions so it's one or two messages. Get these answers before you show any later-year figure. If the user doesn't know a rate, ask whether to hold the amount flat, and label that as their assumption.
3. Work out each later year from the answers. Change `year` and move every `start`, `end`, `after` and `due_by` with it. Leave out income that has stopped, since an income item can't be `$0`. A bill that has stopped can stay as an event with `"estimate": 0`, which needs both `start` and `end` when it uses `match`.
4. Check each year with `admin { "entity": "plan", "action": "upsert", "dry_run": true, "document": { ... } }` and read its `warnings`. If a later year already has a saved plan, the dry run compares against it: say so.
5. Show one row per year (income, everyday spending, events, net), with the assumptions listed under the table. Money drawn from investments or other outside sources (`funding`) isn't income: give it its own column. Save a later year only if the user asks for that year.

#### Choose and label dates for fund calls

When the household has promised money to private funds, part of it may not have been called yet.

- Read the totals. With the `investments` tool listed: `investments { "positions": { "segment": "fund", "rollup_by": "segment" } }`. Without it: `query { "vested_interest": true, "segment": "fund", "rollup_by": "segment" }`. An empty answer means no fund commitments are recorded.
- `unfunded` is everything promised and not yet paid, so it **includes** calls already announced (`pending_calls`). The amount with no date is `unfunded` minus `pending_calls`, per currency. Never add currencies together.
- Announced calls are in the forecast on their due dates when those fall inside it. The rest has no date anywhere. Ask the user when they expect it, and how much each time.
- To see the effect, `query { "forecast": true, "forecast_months": 12, "scenario": { "add": [{ "name": "Assumed fund call", "amount": <amount>, "freq": "once", "start": "<date>" }] } }`. It saves nothing. A date past the forecast's last day comes back under `scenario.not_counted`.
- Say which calls are announced, which dates are assumed, and how much is left with no date.

### Step 3: Preview before saving (`dry_run: true`)

**First, check last year's income tax (US households).** Income tax paid straight to the IRS or a state is easy to leave out of a plan. Read the year before the plan year:

```json
query { "tax_ledger": true, "start": "2026-01-01", "end": "2026-12-31" }
```

- Compare the plan's income tax items with two sources: the bank payments in `payments` (ignore Property Tax) and, when present, the filed records in `income_tax.on_record`.
- The two can hold the same payment. `income_tax.could_be_same` lists the likely pairs, so don't count those twice, and don't add the two totals together.
- If that year isn't over, or the payments look incomplete, say so. A payment early in the year may have been for the year before. Tax withheld from paychecks isn't here, and take-home pay is already net of it.
- **If payments are there and the plan has no income tax item,** tell the user both facts and ask whether to add dated items, and for what amounts. Show last year's amount as last year's, never as this year's. Don't add an item on your own. If they want one, check `suggested_tax_items` first (Step 2), which also takes the payment out of the everyday base.
- If a total rests only on payment confirmations, it may be incomplete: the `taxes` skill says how to tell and what to file.

**Then run the dry run.**

Before saving ANY new plan or revision, run a dry run so both you and the user see exact numbers:

```json
{
  "entity": "plan",
  "action": "upsert",
  "document": { ... },
  "dry_run": true
}
```

Inspect:
- `warnings` (tag typos, category-tag vs transaction-tag mistakes, or overlapping event matchers).
- `diff.structural` and `diff.actuals` (how every income item, event, and the everyday base moves `before` → `after` year-to-date actuals).
- `moved_claims` (whether reordering or adding an event shifts posted transactions from another item or base).
- **Cash effect, for this year or next:** `query { "forecast": true, "forecast_months": 12, "plan_document": { ... } }` runs the cash forecast with the unsaved document. Only dated items move it: events with `match`, `start` and `end`, and income or funding with `due_by`. Everyday spending still comes from recent history, not from `base`.

Ask the user to confirm before writing. When they confirm, call `upsert` without `dry_run`. On revisions (`rev > 1`), pass a plain `reason` capturing *why* the plan changed (for example, `"Added summer Italy trip and raised groceries limit"`).

### Step 4: Revise a saved plan

1. Read the current plan (`admin { "entity": "plan", "action": "get", "year": <year> }`) and its pace (`query { "plan_status": true, "year": <year> }`). Notice `get`'s output is already valid `upsert` input.
2. Apply only the requested edits (keep existing items intact unless changing them).
3. Always preview with `dry_run: true` first to verify `diff` and `moved_claims`, then save with `reason` after confirmation.
4. Note: `admin { "entity": "plan", "action": "get", "year": <year>, "revision": "diff" }` shows how the year evolved from Revision 1 (`original`) to today alongside the dated reason trail.

### Step 5: Check pace (`plan_status`)

When the user asks how they're tracking or whether a purchase fits the plan:

Call `query`:

```json
{ "plan_status": true, "year": 2027 }
```

Report plainly:
- **Everyday base pace:** `base.ytd_actual` vs `base.ytd_expected` (`base.pace_pct` — 100% is right on seasonal schedule, under 100% is under pace, over 100% is ahead of pace). Mention `view: "adjusted"` if temporary spikes were accrued across months with adjustments.
- **Big events:** status (`upcoming`, `underway`, `done`), `est` vs `actual`, `over_pct` if over budget, and any `contested` flag (`n`, `amt`, `won_by`) when two tags claimed the same spend.
- **Income:** `received`, `pending`, `past_due`, or `unmatched` items.
- **Spending limits & exceptions:** any `over`/`under` guardrail and open `exceptions`.
- **Year-end landing:** `forecast.projected` (`actuals_ytd` + remaining events + remaining seasonal base).
- **Funding:** when `funding` is present, how much planned spending is covered by money from outside the everyday accounts, and any `uncovered_gap`. Mention `unattributed_transfer_outflows` as money out that Cashflow couldn't place, not as a problem.

**If a cash forecast shows a shortfall, look just past its end.** Dated plan income and funding that fall inside the forecast are already in its balances. Compare the forecast's last day with `due_by` on the plan's income items that haven't arrived. Its `warnings` also name planned income and funding it leaves out because they are due later, past due, or (funding only) undated. Name each one due after the last day, with its amount and date, and say it is not in the forecast. Don't say it removes the shortfall: it arrives later. A past-due item may not come at all, so ask about it.

**What-ifs ("can we afford…", "what if…").** All of these are read-only. Use only numbers the user gives you, and ask for any that are missing, such as a loan's rate and term:

- **The year's plan:** `query { "plan_status": true, "year": 2027, "plan_scenario": { "scale": [{ "kind": "income", "name": "<item name>", "factor": 0.5 }], "override": [{ "kind": "event", "name": "<item name>", "amount": <amount> }] } }`. `kind` is `income`, `event` or `funding`. Names under `plan_scenario.unmatched` matched nothing. The base, spending limits and exceptions stay as saved.
- **Cash over the coming months:** `query { "forecast": true, "scenario": { ... } }`, with `baseline` returned beside it:
  - `add` a one-time (`"freq": "once"`) or regular amount (money out unless `"direction": "inflow"`); `remove` or `scale` regular ones by name.
  - `events` moves, changes or drops one occurrence, by the exact `ref` the forecast gave it.
  - `loans` takes `name`, `apr_pct`, `months`, and either `amount` or the `monthly_payment` they can manage.
  - `stop_income_for` stops one person's assigned income from a date: `{ "person": "<name>", "from": "<date>" }`.
  - `monthly_variable_spending` and `monthly_variable_income` replace the everyday averages.
- **Housing and debt against income, or loan offers side by side:** only when the `investments` tool is listed, `investments { "liabilities": { "income_share": true } }` gives monthly housing and debt payments as a share of take-home pay, and `compare` takes one to four `offers`, with `replace_liability_id` to weigh a refinance. Report the share. Cashflow sets no limit for it, so don't call it high or low.

**Savings goals.** `admin { "entity": "savings_goal", "action": "list" }` shows cash goals with what's saved, the finish month, and the monthly amount a target date needs. A forecast by days (`forecast_days`, not `forecast_months`) shows planned set-asides as `ending_bal_after_goals`, beside an `ending_bal` they don't change. To save a goal (`create` with `name`, `target_amount`, and optionally `target_date`, `planned_monthly`, `goal_accounts`), get a yes first. There is no dry run for it.

Notice that `query` summary and `digest` also report when a plan exists for the period's year (`plan: { year, revised, pace_pct?, see: "plan_status" }`), and `include: ["targets"]` sets `targets.plan_year`. Never tell a user they don't have a plan when `plan` is present — follow up with `plan_status` for the full picture.

## Key rules

- **Never save without user confirmation.** Preview edits with `dry_run: true` first, and always ask before calling `upsert` without `dry_run`.
- **Never write plans from a blank page.** Start with `propose` (or `get` when revising).
- **Never supply an assumption.** Rates, dates, amounts and thresholds come from the user or the household's data. Label each assumed figure and say who gave it.
- **Use human names, never raw IDs.** Use `preview.resolved` labels in prose, keeping UUIDs/slugs strictly inside tool payloads.
- **Describe without lecturing.** Show the trade-off in dollars and savings rate; let the household pick the priorities.
