# Changelog

## 0.9.14 (2027-01-01)

- Antigravity README: match the main README. Mark `investments` and `investments_write` as preview and describe what they do now, drop documents and file imports from `admin` (they are in `files` and `files_write`), and list the `frameworks` skill

## 0.9.13 (2027-01-01)

- benefits: set the income cutoff by household size (250% of the federal poverty level) instead of a flat $80,000, which was too high for one person and turned away large families that could still qualify for WIC; ask household size before applying it; above it, still check children's health coverage and energy bill help, where some states set higher limits
- benefits: flag EITC by the limit for the family's children and filing status, not a flat $62,000; use the tax year 2026 EITC limits and credits; list the state limits for children's coverage; tidy the state headings
- benefits: leave one-time money out of yearly income, and use recent months after a drop in pay, so neither turns someone away; read income by category and by month, which the old queries didn't return; above $250,000, stop without asking household size

## 0.9.12 (2027-01-01)

Planning steps from adam-messinger/cashflow#5115, and the planning reads Cashflow now has:

- plan: check last year's income tax payments before saving a plan, and ask before adding a tax item
- plan: carry a plan forward several years, asking what continues and how it changes before showing figures
- plan: split a budget by quarter or month with dated `match` events, and say how the cash forecast treats them
- plan: work out how much promised fund money has no call date (`unfunded` less `pending_calls`), and label assumed dates
- plan: when a forecast shows a shortfall, name plan income due just after it ends
- plan: preview an unsaved plan's cash effect, run what-ifs on the plan or the forecast, and read savings goals and funding gaps
- taxes: say when a payment total rests only on confirmations, and read a filed state account record directly
- frameworks: mention `income_share` and `compare` on the debt read, where that tool is listed

## 0.9.10 (2027-01-01)

Fixes to what the skills assume about the data Cashflow returns:

- cards: fuel is the `Fuel` category (`Gas` is the home utility bill); drop category names that don't exist; read only bonus categories by account so the 50-row limit doesn't cut the table short; a few dollars of interest no longer stops the rewards advice, and only card interest counts
- plan: settle missing income before quoting totals or a savings rate; say what to do when there isn't enough history for a draft; on a rolled-forward draft, read actual income separately, since `trailing_income` isn't returned there; `current_pct` is the draft's own savings rate, so read the actual one from the summary; check for late property tax bills before adding tax items
- drift: compare matching months when the prior year is only partly covered; when spending outgrew income, also say whether more went out than came in
- burnrate, enveloping, frameworks: take the monthly bill total from `subscriptions.total.monthly`, because `recurring.totals.monthly_expenses` subtracts repeating money in; `monthly_financing` is signed, so add the size of a negative figure
- burnrate: don't count a card payment on top of that card's own charges
- benefits: don't read a short history as a year of income; ask for gross pay; one cutoff ($80,000) instead of two that disagreed
- enveloping: leave investment contributions and savings goals out of the per-check bill sweep; compare the per-check sweep with the paycheck before suggesting it; count regular withdrawals from investments as a way bills get paid; judge an existing bill account by its own money in and out
- debt: look for interest by category first and search descriptions only for what it misses
- taxes: use `filing_window` and `after_year_end`, which replaced `next_january`; neither lists property tax
- setup, recap: payments to people are in `P2P`, not "Peer Payments"
- setup: read last month as well as this one, which is nearly empty early in a month
- leaks: stop relying on `large_new_merchant`, which Cashflow doesn't return

## 0.9.9 (2026-12-31)

Fixes from running the 0.9.8 skills against a live account:

- drift: when income and spending grow together, check the savings rate before saying someone is keeping up with income
- plan: on a rolled-forward draft, read `carried_event_overlap` and the dropped events in `notes`, since `candidate_tag_events` isn't returned there; move overlapping spending from the base to its event instead of only lowering the base
- recap: take the 30-day cash forecast from the household forecast, not from `recurring`, which covers only accounts tagged `bills` when there are any

## 0.9.8 (2026-12-31)

Fixes from running every skill against a live account:

- drift: read the adjusted view as well and say which one the headline uses; use the `vs_prior` fields Cashflow returns (`prior`, `chg`, `pct`); don't quote a percent change from a negative or near-zero figure; tell lumpy income apart from a real pay drop
- burnrate: drop the `recurring` prior-period comparison, which Cashflow ignores, and report changes from `subscriptions`; forecast the whole household, not only accounts tagged `bills`
- frameworks, debt: stop suggesting `exclude_tag: ["one-time"]` on its own, which can drop one-off income and keep the spending it paid for
- plan: handle a target year that already has a plan; say how much tagged trip and project spending is inside the proposed base; offer `suggested_tax_items`
- tidy: leave pending charges out of the uncategorized lists and count; page the rule list; warn that many large clusters are different businesses
- trips: check a hotel, flight or rental's confirmation before matching it by charge date, since it may be a deposit for a later trip; a tag that isn't a trip no longer counts as already tagged
- taxes: show `payments.on_record` beside `paid`; get `cannot_see` from `tax_documents`; mention `foreign_accounts`, `compensation_equity` and an incomplete `status`
- insurance: say when a premium change spans several renewals (`skips_terms`)
- recap: compare a running period with the same number of days (`prior_period_elapsed`); the forecast comes from `recurring`, not `accounts`; add related charges together before deciding what is a one-off
- cards, leaks: use category names that exist (`Rental Car`, `Streaming`; foreign transaction fees are in `Bank Fees`)
- enveloping: judge an existing bill account by its own inflow and outflow; explain why the per-check sweep and the share of take-home differ
- setup: page the rule list
- setup, enveloping: generic names in the examples

## 0.9.7 (2026-12-31)

- setup: run `apply_rules` only after creating more than one rule, and say why. Creating a rule already applies it, but rules created in parallel can miss each other when they match the same transactions.

## 0.9.6 (2026-12-31)

- tidy: drop the `apply_rules` call after creating a rule. Cashflow already applies a new or updated rule to past transactions and refreshes recurring charges (cashflow `#4985`).

## 0.9.5 (2026-12-30)

- tidy: new phase for a business owner's own company showing up as the merchant on outgoing payments. It spots likely names in the bank memo, asks whether the business is theirs, then previews and saves rules. Payment platforms, transfers to the company and people's names are left alone.

## 0.9.4 (2026-12-30)

Fix calls in live skills that Cashflow refused or answered in the wrong order (`#54`):

- tidy, trips, leaks: sort by `amount`, not `-amount`, to get the largest expenses first; amounts are signed, so `-amount` returned refunds first
- tidy: rule previews use flat fields (`description_pattern`, `set_category_name`, `set_party_name`), and creating the rule passes the preview's `token`
- tidy: one-off fixes target transaction ids; filter-targeted `annotate` calls preview first and pass the `token`
- tidy: the remaining count asks for `count` and includes `Other Expense`, where untriaged charges usually sit
- leaks: replace the by-count gambling scan (`sort: "n"` is not a valid sort) with one keyword scan
- cards: use `last_90d`; `trailing_3m` is not a valid period
- marketplace.json carries the plugin version
- CI checks JSON files, version parity, skill frontmatter and known-bad call patterns on every pull request

## 0.9.3 (2026-12-27)

Skill calls match Cashflow's current tool contract (cashflow `#4725`):

- insurance: `query` takes `asset` at the top level, not inside `filter`; use `investments { assets }` only when that preview tool is listed
- frameworks (Ramsey): steps 5 and 6 work without the preview `investments` tool
- taxes: drop the fallback to the deprecated `admin { entity: "document" }`; refresh the connector instead

## 0.9.2 (2026-12-26)

Cashflow's `{ subscriptions: true }` now lists every repeating charge neutrally (`scope: "repeating_charges"`, cashflow `#4514`) and no longer decides what is a subscription or trial trap:

- burnrate: sort repeating charges into subscriptions, fixed obligations and other repeating spending in the skill, instead of reading `subscriptions.total` (which now includes rent and bills) as the subscription share
- leaks: propose which charges are subscriptions or trial traps, and save the `subscription` / `trial-trap` tag only once the person confirms; ask before counting a `twice` pair, which now covers bills; count only confirmed items in the headline
- recap: call new, repriced and stopped items repeating charges, not subscriptions, and read the monthly close's `trial_traps` as tagged ones only

## 0.9.1 (2026-12-21)

Fixes from five framework check-ins run on live data:

- frameworks: pick the income denominator by income shape (the summary's `income`, with and without `one-time`, instead of `paychecks.monthly_avg` alone); stop treating `flows` as a savings total; warn about the two `savings_rate` fields, read `warnings` first and show `plan.pace_pct`; save the chosen framework on an account note, matching README principle 6
- 50/30/20: don't double-count loan minimums already tagged essential; leave taxes and one-off purchases out of needs
- Conscious Spending Plan: source the investments share; fall back to `type: "savings"` accounts when savings tags aren't set
- Ramsey: essential coverage for step 3, 529 balances for step 5, `assets.linked_debt` before calling step 6 done
- Bogleheads: fetch the wiki's current rate cutoffs and date them; read and offer the `emergency-fund` account tag
- FIRE: define invested assets, check `account_map` for unconnected brokerages, name the draw-rate inputs
- debt: interest by account, not party; drop the no-op `type: "pnl"`; add connected cards missing from `liabilities`; infer APR from the balance when interest posted; record leases as `kind: "lease"` with no APR, never an unknown APR as 0%
- enveloping: "all seven" calls; leave `kind: "transfer"` card payoffs out of the sweep

## 0.9.0 (2026-12-21)

- README: add the **Tool and plugin boundary** principles (facts and math in Cashflow's tools, judgment and framework lenses in the skills), and list the preview `investments` / `investments_write` tools
- frameworks: new. Named lenses (Conscious Spending Plan, 50/30/20, Ramsey's baby steps, the Bogleheads investing order, FIRE) over Cashflow's neutral facts; every target is attributed to its framework and passed to the tool as an input
- debt: save balances, APRs and minimums the user gives (a recorded liability with `investments_write` where that preview tool is listed, otherwise the account's note) and read them back instead of re-asking; use `investments { liabilities }` and its payoff comparison when listed, simulating by hand only otherwise; present snowball vs avalanche without picking one
- enveloping: build the per-paycheck sweep from `paycheck_plan { spread: "all" }` and the household's essential/discretionary category tags instead of hand-converting frequencies; drop the CSP percentages and buffer sizes from the neutral skill
- burnrate: state fixed costs as a share of take-home without grading it against Sethi's 50–60%
- plan: remove the stale "default 20% savings anchor" (no longer returned); compare against `frameworks.savings_rate.current_pct` and read `income_shape`
- cards: read and save confirmed card rewards on each card's account note; label point valuations and the rewards table as estimates
- benefits: update the poverty-guideline table to HHS's 2026 figures (it held the 2025 ones under a 2026 label), cite the source, and date the EITC figures

## 0.8.2 (2026-12-19)

- setup: remove retired `set_is_transfer` from transfer rule examples
- taxes: confirm and unlink expected tax forms with `files_write` `update` (`add_links.tax_forms` / `remove_links.tax_forms`), matching cashflow `#4461` (with a stale-cache fallback note for older connectors)
- debt: ensure the skill uses only the default MCP tools (`query`) without allowlisted `investments` tools

## 0.8.1 (2026-12-17)

- plan: remove inline colons from SKILL.md frontmatter description so `ant apply` parses the YAML cleanly

## 0.8.0 (2026-12-17)

- plan: new. Draft, shape, preview, and check the household's annual financial plan (`admin { "entity": "plan", "action": "propose" }` + `upsert { "dry_run": true }` + `query { "plan_status": true }`): handles Jan–Sep current-year selection, 3–11 month partial-history annualization, in-progress Q4 roll-forward protection, 3-number preview with monthly and per-paycheck annual-bill set-asides, savings-rate and base shaping options, dry-run revision diffs (`diff` + `moved_claims`), and pace checks
- burnrate, drift: add one-line bridges to `/plan` when turning recurring obligations or year-over-year drift into an annual spending plan

## 0.7.5 (2026-12-15)

- recap, setup, drift: the server's `net` is now income − expenses in every report, and the all-accounts figure is `net_cash_flow` (replacing `change_in_cash` and the old cashflow `net`). recap and setup read what's left from `net` and keep `net_cash_flow` apart from the income comparison; drift reads `vs_prior.net.pct` (cashflow #4153)

## 0.7.4 (2026-12-15)

- recap, drift, debt: stop sending `include: ["ratios"]` / `["anomalies"]`, which the server rejects; read the savings rate from `sources_uses.ratios.savings_rate` (always returned by summary) and treat a missing rate as the low-income signal (cashflow #4104)

## 0.7.3 (2026-12-11)

- insurance: give each home and car a `tag`; charges carrying it (and premiums of a policy covering only that asset) make up its cost of ownership, `query` `filter.asset`, and a health check for home and car charges with no asset

## 0.7.2 (2026-12-11)

- insurance: the files page no longer has a confirm step, so the skill no longer tells the person to confirm rows there; phones read back as plain strings

## 0.7.1 (2026-12-10)

- antigravity: add `.antigravity-plugin/` manifest, `mcp_config.json`, and Marketplace README
- leaks: tighten prose under 24 KB so Antigravity loads the full skill body without truncation

## 0.7.0 (2026-12-09)

- insurance: new. The household's insurance inventory from one `files { insurance: {} }` read: policies with their declarations pages, the homes, cars and people each covers, the charges that pay each one, renewals, premium changes and loose ends. Builds it from declarations pages already filed (`files_write` `asset` and `insurance` upserts, amounts as printed, missing fields marked), asks the one completeness question once, and leaves confirming to the person on the files page. Never advice about coverage, limits, deductibles or carriers

## 0.6.5 (2026-12-05)

- taxes: a scanned or photographed form gets its text with `files_write` update `transcription`, so it can be searched

## 0.6.4 (2026-12-05)

- leaks: a subscription is now any steady charge that isn't an obligation (plus Media, Gym and trial traps); the person moves one in or out with its `subscription` tag instead of recategorizing, and `check_category` is gone

## 0.6.3 (2026-12-04)

- taxes: file a form with `files_write` add (the upload files it) and list a year's documents with `files` find; confirming which document answers an expected form stays on admin link
- README: lists the new `files` and `files_write` tools (seven tools)

## 0.6.2 (2026-12-04)

- leaks: the subscription review now lists trial traps first (one-time tools and trials that became recurring, in any category), then subscriptions by category name; each item's `first` and `paid` give what it has cost. Surface traps before paid-twice, and count them in the headline

## 0.6.1 (2026-11-25)

- taxes: filing a form needs file access; without it, the person is sent to an assistant that has it, and the rest of the year carries on with what is already filed

## 0.6.0 (2026-11-24)

- taxes: new. One tax year for a preparer from one `{ tax_packet: true, year }` read: forms still outstanding, the recorded 1099 figures per holder, every gap and private exit, tax payments (with January's possible Q4 estimate), and the `next` list worked with the person: filing forms, confirming ones a title cannot name (`link_tax_forms`), recording 1099s with a dry run first, and the Form 8949 CSV. Falls back to the three reads it composes on an older connector. Never a tax calculation; never sends without a yes

## 0.5.1 (2026-11-04)

- setup: money in vs money out is stated as income − spending from the summary's `income` and `expenses`, never `net`; `net` is labelled as the change in cash after transfers and never called "more than came in"; any "N cards" count comes from the list it names (#24)
- recap: the headline's "what's left" is income − spending, not `net`; counts in the text match the list

## 0.5.0 (2026-10-22)

- leaks: the subscription section starts from one `{ subscriptions: true }` call (Cashflow decides what a subscription is, what competes, what is paid twice, what stopped and what looks new) instead of re-deriving it from `recurring`; restores the Apple-receipt workflow (match receipts to `billed_through.apple.recent` by same day and total) and adds cancelling rules (one service at a time, with a yes; Apple-billed subscriptions are cancelled at Apple); "possible duplicates" in the anomalies section are now "possible double charges"
- burnrate: the burn comes from `recurring.totals`, and the subscription share from `subscriptions.total`
- recap: new, repriced and stopped subscriptions come from `{ subscriptions: true }`

## 0.4.1 (2026-10-22)

- trips: load existing trips from one paged `tag_report` call instead of one query per tag; cap cashflow calls at 3 per message; bound per-trip detail to the trip's dates; report every trip in one call

## 0.4.0 (2026-04-14)

### New Skills
- **optimize-subs** — Subscription audit with Apple receipt email parsing
- **optimize-cards** — Credit card rewards optimization
- **burn** — Burn rate and runway analysis
- **fishy** — Anomaly detection and suspicious charge audit
- **setup** — First-time onboarding guide

### Improvements
- Improved skill descriptions for better triggering
- Added "why" sections to skills explaining when they're useful

## 0.3.5 (2026-04-13)

- Improved tidy skill with incremental cleanup workflow
- Added clusters query mode support to tidy
- Added apply_rules steps and re-run guidance
- Date filter examples in tidy skill

## 0.3.4 (2026-04-12)

- Filter Phase 1 to expenses only in tidy skill
- Rewrite tidy skill for incremental cleanup

## 0.3.2 (2026-04-10)

- Added tag-trips skill for travel expense organization
- Improved recap skill with year-ago seasonal comparison

## 0.3.1 (2026-04-09)

- Initial public release with recap and tidy skills
- OAuth authentication with cashflow.tech
- Three MCP tools: query, annotate, admin
