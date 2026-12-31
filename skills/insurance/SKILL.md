---
name: insurance
description: Build and keep the household's insurance inventory from what is already on file. Which policies they have, which charges pay each one, what each covers (homes, cars, people) and what renews next. Triggered by "what insurance do I have", "insurance inventory", "list my policies", "which charges are insurance", "when does my car insurance renew", "did my premium go up", "file my declarations page", "my policies". Use this skill whenever the user asks what they hold, what they pay for it, or files a declarations page. Never for advice about what to buy.
---

# Insurance

Put the household's insurance on one page: each policy, the declarations pages behind it, the charges that pay it, what it covers and when it renews. Cashflow keeps the facts the household's own documents and words give. It **never** recommends coverage, limits, deductibles or carriers.

## Why this matters

Most households pay several carriers and can't say, on one page, what they hold. The declarations pages are often already filed, and the premiums are already in the charges. What's missing is the tie between them: which charge pays which policy, which page is the current term, which car a policy still covers. Building that once from the documents means asking the person only what the documents can't say.

## Query budget

- **At most 3 cashflow tool calls in one message**, and wait for them before sending more.
- One `files { insurance: {} }` read gives the whole inventory and everything computed from it. Read it first, and again after a round of writes.

## Workflow

### 1. Read what is on file

```json
files { "insurance": {} }
```

If the answer is only a `note` that the files page isn't open for this household yet, say so and stop. Writes would be refused too.

The answer has the inventory (`policies` with their `editions`, `assets`, `people`) and what Cashflow computed from the charges: `premiums`, `ambiguous`, `premiums_with_no_policy`, `billed_to_group`, `no_premium_seen`, `renewals`, `premium_changes` and `gaps`. Every row carries `version` (needed to change it), and who last changed it and when.

### 2. Find the declarations pages already filed

```json
files { "find": { "type": "policy" } }
```

Read each with `files { "get": { "file": "<id>", "text": {} } }`. For each page, work out:

- **Which policy it belongs to.** Same carrier and policy number as one already listed: it is that policy's page. A new number from the same carrier that names the old one: a replacement (`replaces`).
- **Which term.** A page whose term has ended is a **prior term** of a current policy, not a second policy. A page for a car or home the household no longer owns belongs to an ended policy (`status: "ended"`) or a sold asset. A title policy has a one-time premium and no term end.
- **What it covers.** The home's address, or the car's year, make and model, and the **last 6 characters of the VIN only**. For life, disability and health: whose life or health, and who owns the policy.

### 3. Record it

Write in this order, so each row can point at the last: the asset, then the policy, then the edition.

```json
files_write { "items": [{ "asset": { "upsert": { "kind": "car", "name": "Blue Subaru", "year": 2021, "make": "Subaru", "model": "Outback", "vin_last6": "123456" } } }] }
files_write { "items": [{ "insurance": { "upsert": { "policy": { "carrier": "Example Mutual", "line": "auto", "policy_number": "...", "billing_names": ["Example Mutual"], "claims_phone": "...", "covers": { "assets": ["<asset id>"] } } } } }] }
files_write { "items": [{ "insurance": { "upsert": { "edition": { "policy": "<policy id>", "kind": "renewal", "term_start": "2026-03-01", "term_end": "2027-03-01", "term_premium": 1640.50, "installment_count": 12, "installment_amount": 136.71, "installment_cadence": "monthly", "coverages": [{ "label": "Bodily injury", "limit": "250,000/500,000" }], "basis": { "term_premium": { "source": "document", "page": 1 } }, "document": "<file id>" } } } }] }
```

- **Copy, don't compute.** Amounts, limits and deductibles go in as printed. A field the page doesn't show is left out and marked `{ "source": "missing" }` in `basis`. Never fill one in from what is typical.
- **`billing_names`** are the names the charges come under in the transactions, which may be a payment processor rather than the carrier. Look at the charges before guessing.
- **`billing_group`**: a label shared by policies the carrier bills as one charge, so their installments are matched as a sum.
- **`tag`** on an asset: a short name such as `regent-st` or `blue-subaru`, one per home or car. Charges tagged with it (annotate `tag`, or a rule's `set_tag_name` for a recurring bill) count toward that asset's cost of ownership, and `query { "asset": "blue-subaru" }` lists them (an asset id works too). When the preview `investments` tool is listed, `investments { "assets": { "asset": "blue-subaru" } }` gives the cost of ownership itself. Premiums matched to a policy that covers only that asset count without a tag. `health` lists home and car charges that belong to no asset.
- **`paid_by`**: `escrow`, `payroll`, `employer`, `benefit` or `someone_else` when the household's own accounts don't pay it. A policy paid from escrow or through work has no premium in the charges, and that's expected.
- **Each declarations page is its own filed document** of type `policy`. File a new one with `files_write` `add`, never `add.replaces`: a renewal doesn't replace the old term, it follows it.
- To change a row that exists, send its `id` and `version`. A `conflict` means it changed since you read it: read again. A write that changes nothing answers `unchanged`.
- **Never put secrets in a field**: no full card or account numbers, logins or SSNs. They're refused.

What you write shows on the files page (Files, Insurance) right away, with nothing for the person to confirm. A family may call the claims number you store, so check each phone number against the printed page before you write it.

### 4. Work from what is on file

- The inventory is drawn from the homes and cars on file, the charges Cashflow sees and the declarations pages filed. Don't ask whether the household has other policies. A charge no policy explains is in `premiums_with_no_policy`: list it as an unmatched payment, with its billing name, amount and dates. A charge in `billed_to_group` was paid to a billing group's carrier but doesn't equal the group's installments: list it under that group, not as a missing policy, and don't split it across the policies yourself.
- **A charge two policies could pay** (`ambiguous`): ask which policy it pays. The person settles it on the files page by linking the charge. Don't guess one.
- **Beneficiaries**: only as the household states them, with the date they last checked with the carrier. Never infer them.
- Anything else a page leaves out: ask in one question, not a survey.

### 5. Present the inventory

Lead with the count: "N policies on file, M renew in the next 60 days." Then:

1. **Policies**, grouped by what they cover: each home and car, then people, then the rest. Carrier, line, how paid, and the current term.
2. **What pays each one.** From `premiums`: the charges matched over the last 12 months and their total. Say when a match is approximate (derived from the term premium rather than a printed installment).
3. **Renewals** in the next 60 days, and policies whose last term on file has ended (`gaps` with `term_ended`): the newer page may not be filed yet.
4. **Premium changes**: from one declarations page to the next, or when the installments stepped at a renewal. State the before, the after and the percent. A change with `skips_terms: true` compares pages with one or more terms missing between them, so give the dates of both and say it spans several renewals. Never say whether it's high.
5. **Loose ends.** `premiums_with_no_policy` (insurance charges no policy on file explains), `no_premium_seen` (a directly paid policy with no matching charge), and `gaps` (a home or car no policy covers, a policy still covering a sold car or someone who left the household).

Present loose ends as **facts about what is on file**, not as advice. "No policy on file covers the lake house" is a fact. "You should insure the lake house" is advice, and this skill never gives it.

## Key Rules

- **No advice, ever.** Never recommend coverage, limits, deductibles, carriers, or buying or dropping a kind of insurance. Asked "which deductible should I pick?" or "do I need umbrella insurance?", say that's a question for their agent or a licensed adviser, and offer what's on file that they could bring to that conversation.
- **Facts from their documents and their words.** Copy what's printed; mark what's missing; never fill in a typical value.
- **VIN: last 6 only.** Never store or repeat a whole VIN, a full account number or an SSN.
- **No claims, quotes or contacting anyone.** Cashflow doesn't file claims, compare quotes, log in to a carrier or call an agent.
