---
name: leaks
description: Comprehensive audit of money leaving the user's accounts in ways they're likely not tracking — subscriptions (active, zombie, price-creeped, free-trial converts), fees (overdraft, NSF, ATM, foreign-transaction, late, account, wire), interest charges and finance fees, predatory products (EWA, payday, BNPL stacking), gambling deposits with escalation patterns, and unintended leaks like duplicate charges and billing errors. Triggered by "where am I leaking money", "audit my subscriptions", "find hidden charges", "anything fishy", "what am I paying for", "check for duplicates", "fees", "interest", "subscriptions", "where's my money going wrong", "bank fees", "what's draining my account". Use this skill whenever the user asks about money leaks, recurring charges, fees, fraud, anomalies, suspicious activity, subscription audits, or wants a comprehensive look at what's bleeding from their accounts beyond their intentional spending.
---

# Find the Money Leaks

Audit money leaving the user's accounts in ways they probably aren't tracking: subscriptions, fees, interest, predatory products, gambling, and billing mistakes.

## Why this matters

People notice rent and groceries. They miss the $4.99 forgotten trial, the $35 overdraft fee, $480/month in card interest, EWA paycheck fees, or a 4-provider BNPL stack. Surface the annual total without lecturing or prescribing so the user can decide what to do.

## Approach: prefer categories over keyword search

Most fees and interest are already categorized ("Bank Fees", "ATM Fees", "Interest Charges", "Late Fees"). Grouped category queries give accurate totals in one call without false positives. Use keyword search only where the taxonomy lacks coverage (specific gambling sites, EWA apps, BNPL providers).

**Start by listing categories**, then run grouped queries against fee/interest categories. Fall back to keyword search only when needed.

## Workflow

Run all eight sections in order. Each is independent — omit any section that returns nothing (no "no fees found" filler).

### 0. Discover the user's category taxonomy (one query, used below)

```json
{ "entity": "category", "action": "list" }
```

(via `admin`). Cache the result and look for categories matching:

- Fees / Bank Fees / Bank Charges / ATM Fees / Late Fees / Service Charges
- Interest Charges / Finance Charges / Interest Expense
- Gambling
- BNPL & Installments / Cash Advance
- Any other fee/interest category in the user's taxonomy

### 1. Subscription leaks

One call lists the evidence. Cashflow finds the repeating charges and computes their costs, overlaps, duplicates and stops, so don't re-derive those from `recurring` or detail rows. It doesn't decide which charges are subscriptions or trial traps. That call is yours to propose and the user's to confirm.

```json
{ "subscriptions": true }
```

The response has `scope: "repeating_charges"`: every live repeating expense or uncategorized charge, **including rent, utilities, insurance and groceries**. `total` covers all of it, so never call `total` the subscription total.

**Pick out the subscriptions first**, from `traps` and `categories`:

- Tagged `subscription` in `tags`: the household already said so. `labeled_subscriptions` totals only these.
- Untagged: propose the ones that are plainly cancelable services (streaming, music, software, news, gym, memberships, apps; a known `service` and a small or absent `stddev` support it, but a steady amount alone doesn't, since rent is steady too). Leave out obligations: rent, loans, insurance, utilities, taxes, tuition, childcare. Internet and phone are bills, but worth listing when the user asks what they could renegotiate.
- `subscription_labels: "none_set"` means nobody has tagged any yet, not that there are no subscriptions. `"user_labeled"` doesn't mean the tags are complete.

Say which ones are your reading. Once the user confirms or corrects one, save it with `admin { entity: "recurring_series", action: "add_tag" | "remove_tag", id, tag: "subscription" }` (or `tag: "trial-trap"`). Tags persist, and no recategorizing is needed. Don't tag on your own inference.

Each item includes `monthly`, `yearly`, `first` and `paid` (total since first charge). Surface in order (skip absent ones):

- **Trial traps** — one-time web tools or trials turned recurring (PDF/form fillers, people-search, credit-score trials), any category. `traps` holds only series already tagged `trial-trap`, and is absent when there are none, so also scan `categories` for untagged ones by name. State monthly cost and `paid` since `first` ("IdentityIQ: $34.99 a month, $510 since September 2025"), and ask if meant to keep. Call an untagged one a possible trap.
- **`twice`** — same service or merchant billed on two series this cycle (e.g., two Audible plans, Spotify Family + Individual, Google One on two cards). Name both charges and accounts. It covers bills too, and two insurance policies or two electric meters can be legitimate, so ask before calling it a duplicate.
- **`overlap`** — competing services side by side with combined monthly/yearly cost ("Netflix, Hulu and Peacock: $46 a month"). Ask whether they still use each; never tell them to cancel. `bundled` flags one already included in another ("Amazon Prime includes Prime Video").
- **`looks_new`** — 2–3 monthly charges of the exact same amount, not yet confirmed as recurring. Some are converted trials; others are ordinary new bills (check `cat`), so call them new repeating charges, not new subscriptions. Ask if theirs; tagging the transactions `one-time` drops them. Food, Shopping and Entertainment are never checked here.
- **Price changes** — items with `price { was, now, since }`, bills included.
- **`stopped`** — any repeating charge with none in two cycles, bills included; offer to mark ended.
- **`billed_through.apple` / `.google`** — see "Apple bills" below.

**Section headline**: yearly cost of trial traps the user doesn't want + the extra charge in each confirmed `twice` pair + any other confirmed unwanted subscriptions, counting each series once. Before they answer, show possible traps and duplicates as "up to $X a year to check." Give the summed `yearly` of the subscriptions you listed only as context ("about $1,140 a year in subscriptions"), not a leak.

#### Apple bills

Apple lumps App Store subscriptions and one-off purchases under one payee. `billed_through.apple.not_in_list` is Apple spend unexplained by the listed repeating charges.

**If you can search email:**

1. Search `from:no_reply@email.apple.com subject:"Your receipt from Apple."` over the last 120 days.
2. Match receipts to `billed_through.apple.recent` by **same total on the same day** (allow ±1 day for card posting).
3. Items reading **"Renews \<date\>"** are subscriptions (plan line gives cadence like "(Monthly)", "(7 Days)"); credits, rentals, and in-app purchases are one-offs. One receipt can contain both.
4. "Apple Account" shows whose subscription it is when two people share a card.
5. Newer receipts read cleanly as plain text; older table receipts lose line items in plain text, so read HTML only for matched charges you need to explain (~11k tokens each).
6. Renewal receipt emails are opt-in (~50% of Apple charges have none). Say so, and point to iPhone Settings › [name] › Subscriptions (or reportaproblem.apple.com) for the rest.
7. With the user's OK, record findings using service names only (never an Apple account email):
   - matches an existing Apple series → `admin { entity: "recurring_series", action: "rename", id, new_name: "Canva Pro (Apple)" }`;
   - billed alone on its renewal cadence with no series → `admin { entity: "recurring_series", action: "create", name, frequency, transaction_ids }` from `recent[].id`s. If only inside mixed receipts, state the cost and stop.

**Without email:** report unexplained Apple spend and direct them to iPhone Settings › [name] › Subscriptions (Android: play.google.com → Subscriptions). Never guess app names from amounts.

#### Cancelling

Act only when asked, one service at a time, with explicit confirmation per service — never because two services overlap.

- `via: "apple"` or `"google"` must be cancelled at Apple or Google, **not on the service's own site**.
- With browser access, cancel and report exact confirmation; otherwise tell them where to cancel before `next`.
- Afterward, state the yearly saving (`yearly`) and expected stop date, then run `admin { entity: "recurring_series", action: "update", id, active: false }`. If it charges again, it comes back by itself on the next review.

### 2. Fee leaks — categories first

**Separate fees from interest.** Fees (overdraft, ATM, late, foreign-transaction) are pure friction (goal: zero); interest is debt-carrying cost. Never bundle `Interest Charges` / `Finance Charges` here (those belong in section 3).

From step 0's fee categories, run one grouped query:

```json
{
  "period": "trailing_12m",
  "by": ["category"],
  "category": ["Bank Fees", "ATM Fees", "Late Fees"],
  "include": ["accounts"]
}
```

(Substitute the user's actual category names.)

**Add per-account splits** where card policies differ (mainly foreign-transaction and ATM fees, e.g., "hit on WF cards, $0 on X1"):

```json
{
  "period": "trailing_12m",
  "by": ["account"],
  "category": ["Bank Fees"],
  "search": "FOREIGN TRANSACTION"
}
```

(Foreign-transaction fees have no category of their own; they sit in `Bank Fees`.)

**Split mixed fee categories by party** (e.g., "Bank Fees" combining maintenance, wire, and foreign-tx fees):

```json
{
  "period": "trailing_12m",
  "by": ["party"],
  "category": ["Bank Fees"]
}
```

**Keyword search only when no category covers the fee:**

```json
{ "detail": true, "period": "trailing_12m", "search": "FOREIGN TRANSACTION", "limit": 100 }
```

When a category exists, **never use detail mode for the headline** (foreign-tx can have 500+ micro-rows); group by party instead.

**Output:**
- **Total fees, last 12 months** (headline)
- **By type** — overdraft, NSF, ATM, foreign-transaction, late, with counts and totals
- **By account** when cards differ meaningfully
- **Trend** — last 6 months vs prior 6 (rising or falling)
- **One-time vs chronic** — single-trip foreign-tx cluster vs recurring overdrafts

### 3. Debt-cost leaks — categories first

Look up "Interest Charges" / "Finance Charges" from step 0:

```json
{
  "period": "trailing_12m",
  "by": ["account"],
  "category": ["Interest Charges"]
}
```

Per-account totals pinpoint high-rate cards. **Fallback keyword searches only if no category matches:**

```json
{ "detail": true, "period": "trailing_12m", "search": "INTEREST CHARGE", "limit": 100 }
{ "detail": true, "period": "trailing_12m", "search": "FINANCE CHARGE", "limit": 100 }
```

Filter out rate-disclosure notices, $0 rows, "INTEREST RATE INFORMATION", and "0% INTEREST PROMO".

**Reversals and net total:** report **net total** after refunds/disputes (flag if reversals exceed ~20% of gross charges). **Use monthly time-series for the net headline** rather than by-account sums, which can mask signs:

```json
{
  "period": "trailing_12m",
  "granularity": "monthly",
  "category": ["Interest Charges"]
}
```

Sum monthly values (charges minus negative reversal months) for true net.

**Output:**
- **Total interest paid, last 12 months** — net of reversals (headline)
- **By account** — which cards drove the cost (card identification only, not the headline)
- **Monthly trend** — rising or falling
- **Effective monthly leak** — net total ÷ 12 ("money spent buying nothing")

### 4. Predatory-product leaks — categories first, then party breakdown

Seed categories capturing most of this activity:

- **`BNPL & Installments`** (Credit Payments) — Klarna, Affirm, Afterpay, Sezzle, Zip, Perpay
- **`Cash Advance`** (Financing) — EWA apps (Earnin, Dave, Brigit, MoneyLion, Klover, FloatMe, Empower, B9), payday loans

Query both in one call:

```json
{
  "period": "trailing_12m",
  "by": ["party"],
  "category": ["BNPL & Installments", "Cash Advance"]
}
```

**Inspect rows before counting toward the headline:**

- **Paybacks ≠ borrowing.** Exclude credit-card/plan repayments (`Payment Thank You-Mobile`, `Payment Thank You - Web`, `Direct Debit: <Bank>, Payment`), which sometimes land in `BNPL & Installments` or `Cash Advance`.
- **Traditional installment loans ≠ BNPL/EWA.** Lendmark, Mariner, OneMain, Plain Green, World Finance, RISE Credit are installment debts worth noting separately, not EWA/payday leaks.
- **Inbound EWA principal vs fees.** Advance deposits (inflow) and repayments (outflow) cancel on principal; only **fees and tips** are leaks. Subtract inbound principal from outflows if signed cleanly, or split inflows/outflows in the report.

**BNPL stacking signal:** run the same query for 90 days and flag if 3+ distinct BNPL providers appear (correlates with overdraft risk).

**Effective APR math:** when separate EWA fees/tips appear, show true cost (e.g., $5 fee on $100 for 5 days ≈ 365% APR).

**Keyword fallback:** only if categories are empty AND signals point to usage (chronic overdrafts, low balances, paycheck-correlated outflows). Since `search` takes one literal phrase, query patterns in parallel with specific strings (`EARNIN.COM` not `EARNIN`, `DAVE INC` not `DAVE`; skip `ALBERT` and bare `NSF`) and verify merchant identity on returned rows.

### 5. Gambling leaks — category first, top-parties fallback

Cashflow seeds `Gambling` under `Entertainment` (Plaid's `ENTERTAINMENT_CASINOS_AND_GAMBLING` maps here):

```json
{
  "period": "trailing_12m",
  "by": ["party"],
  "category": ["Gambling"]
}
```

**Sanity-check before headlining:**

- **Vegas-vacation false positives.** One big `LAS VEGAS NV` (or Atlantic City / Reno) charge with no other gambling is likely a hotel or restaurant — flag it as trip spending rather than gambling.
- **Sweepstakes / skill-gaming apps.** Papaya Gaming, AviaGames, Bingo Cash, Solitaire Cash, Funzpoints, Jackpota, and Blitz Win Cash map here via Plaid PFC; separate them as "casual gaming/sweepstakes" and omit NCPG escalation framing.
- **Obvious mis-tags.** Exclude unrelated merchants (e.g., bakeries) caused by PFC errors.

**Fallback — top-parties scan (only if `Gambling` returned empty):** catches historical rows, mis-tags, or Venmo-to-bookie flows:

```json
{
  "period": "trailing_12m",
  "by": ["party"],
  "type": "expense",
  "top": 50
}
```

Scan for:
- **Sportsbooks**: DraftKings, FanDuel, BetMGM, Caesars Sports, Barstool Sports, PointsBet, HardRock Bet, ESPN BET
- **Casinos**: "Casino" in name (verify amount pattern vs restaurants like "Casino Pizza")
- **Lottery**: "LOTTERY" in party name
- **Daily fantasy / prediction markets**: Underdog, Kalshi, PredictIt, Polymarket

Frequent small buys (e.g., $5 lottery tickets) can fall below the top 50 by amount, so also run one keyword scan:

```json
{
  "period": "trailing_12m",
  "by": ["party"],
  "type": "expense",
  "search": "lottery | lotto | casino | sportsbook",
  "top": 50
}
```

If both scans are clean, stop (no further keyword searches).

**If gambling activity is confirmed**, check escalation/clustering across all gambling parties:
- **Last 90 days vs prior 90 days** (escalation)
- **Day-of-week clustering** (Thu–Sat sports betting)
- **Paycheck correlation** — compare against `query { recurring: true, type: "income" }` dates (deposits within 0–3 days of paychecks)

Reporting rules:
- State facts neutrally (annual total, frequency, escalation curve).
- **For severe escalation, clear paycheck correlation, or daily activity**, include the NCPG helpline once (`1-800-MY-RESET`, `ncpgambling.org/chat`). Never repeat, lecture, or diagnose.
- Omit the helpline for modest/occasional activity (e.g., occasional lottery tickets).

### 6. Unintended leaks — anomalies and double charges

Summary mode returns `anomalies` (`large_unusual`, `price_changes`, and others when there are any) automatically:

```json
{ "period": "last_30d", "type": "expense" }
```

For duplicate purchases (not recurring `twice` from section 1), pull recent detail rows, largest expenses first (amounts are signed, so that is `amount`, not `-amount`):

```json
{ "detail": true, "period": "last_30d", "type": "expense", "sort": "amount", "limit": 100 }
```

Flag:
- **Possible double charges** — same amount, same day, different descriptions OR same party charged twice on the same day (exclude known recurring schedules like weekly coffee charges)
- **Unusually large from a familiar merchant** (`large_unusual`, or compare against recent party history)
- **Large charges from new merchants** — Cashflow doesn't flag these. For a large charge in the detail rows from a name you don't recognize, check `query { "detail": true, "party": "<name>", "limit": 5 }` for earlier charges
- **Price changes on recurring bills** (`price_changes`)

Keep the tone calm: "worth a second look," not "fraud."

### 7. Data-quality issues that hide leaks

```json
{ "health": true }
```

Surface only items that distort leak totals:
- **Suspected misclassified income** — large outflows miscoded as inflows
- **Broken Plaid connections** — missing feeds hide leaks
- **Uncategorized large charges** — big uncategorized items (e.g., $2,000) to resolve before trusting totals

Skip orphan parties and empty categories. Frame as: "These might affect what I'm reporting. Worth fixing before trusting the totals."

### 8. Top-line summary

Lead the report with:

- **Total annualized leak** (dollars) — sum ONLY:
  - Section 1 trial traps, duplicates and subscriptions the user confirms they don't want, each series once (never `total`, which includes rent and bills). List unconfirmed ones separately as "to check"
  - Section 2 fees (12m)
  - Section 3 net interest (12m, net of reversals)
  - Section 4 BNPL/Cash Advance fees and net outflows (excluding paybacks and personal loans)
  - Section 5 gambling (excluding sweepstakes apps and flagged Vegas-vacation false positives)
- **Three biggest line items** by annual cost
- **Single highest-leverage move** — follow the numbers (if subscriptions beat fees + interest combined, lead with subscriptions, not fees)
- **Anything urgent** — escalating gambling, BNPL stacking, chronic overdrafts, severe interest drag

## Output format

Lead with the headline total, then sections largest-leak first. Use compact tables and plain English (no jargon). Annual cost is the unit. Omit clean sections silently.

## Arguments

`$ARGUMENTS` narrows scope:
- "subscriptions only" / "fees only" / "interest only" / "gambling only" / "BNPL only" — run only that section
- "last quarter" / "this year" / date range — override default trailing 12 months
- Otherwise — run the full audit

## Performance notes

- **Cache categories** from step 0 — don't refetch
- **Batch independent calls** — run `subscriptions`, fee group queries, and parallel keyword fallbacks together
- **Prefer grouped totals over detail rows** — especially for high-volume foreign-transaction fees
- **Verify keyword matches** — inspect returned rows so short patterns don't false-positive

## A note on tone

Surfacing the annual cost is the job. Don't moralize or prescribe cuts unless asked. For gambling, bank patterns aren't a diagnosis: state the pattern, mention NCPG once when warranted, and move on.
