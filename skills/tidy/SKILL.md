---
name: tidy
description: Incrementally categorize uncategorized transactions, fix miscategorized items, consolidate duplicate merchant names, spot the user's own business showing up as a merchant, and create rules for recurring merchants. Triggered by "tidy up", "clean up transactions", "categorize uncategorized", "organize my transactions", "fix categories", "clean up merchants", "my own company shows up as a merchant", "business payments filed wrong". Use this skill whenever the user wants to improve their transaction data quality — even if they just say something like "my transactions are messy" or "lots of uncategorized stuff."
---

# Tidy Up Transactions

Incrementally clean up uncategorized and miscategorized transactions. Designed to run many times — each run makes a small dent (~10 items per phase).

## Why this matters

Uncategorized and miscategorized transactions make every other skill less accurate — recaps miss spending, burn rates are wrong, and card optimization can't see the real category breakdown. Tidying is foundational work that pays dividends everywhere.

## Prerequisites

Only the cashflow MCP tools are required. Every other data source (email, browser) is **opportunistic** — attempt each, use what's available, skip gracefully if unavailable.

## Researching Unknown Merchants

When you can't identify a merchant from the description alone, try these in order. Stop as soon as one works.

**General knowledge** — start here, it's free:
1. Many raw descriptions contain recognizable merchant names, processor codes, or abbreviations. Try to identify the merchant from what you already know.

**Web searches** (if available) — cheap, no subagent needed:
2. Web search the **cleaned/display name** (e.g. "Tock Inc")
3. Web search the **raw description** — processor codes, location info, or abbreviations often reveal more
4. Web search any **phone numbers or domain names** embedded in the raw description — highly specific identifiers

**Email searches** (if available) — search in the main agent, read in a subagent:
5. Email search the **exact dollar amount** including cents (e.g. "$47.23", not "$47") with a date range near the transaction date. Receipts almost always include the exact amount.
6. Email search the **cleaned merchant name** with a date range near the transaction date

If a promising email result comes back, use a **subagent** (Agent tool) to read the full message and extract just: merchant name, what was purchased, amount. Order confirmation emails are extremely verbose — never read them in the main context.

**Last resort:**
7. **Ask the user** — show the transaction details and ask what it is

## Re-runs

This skill is designed to run repeatedly. On subsequent runs:
- **Phase 1**: Only uncategorized transactions without rules are shown — prior runs' work is already applied.
- **Phase 2**: Skip categories where all top parties already have rules (check with `admin { "entity": "rule", "action": "list" }` and compare party names; the list comes in pages of 50, so follow `cursor` while `has_more`, or look up one name at a time with `"search": "<party>"`). Focus on parties without rule coverage.
- **Phase 3**: Skip clusters where a rule already covers the canonical name. Focus on new or unresolved clusters.
- **Phase 4**: Skip payments a rule already covers. If the user said a name isn't their business, don't ask again in this conversation.

## Workflow

Use the period from `$ARGUMENTS` (e.g. "this month", "last 30 days"), or `last_90d` as default.

### Phase 1: Categorize uncategorized (biggest first)

Start with the highest-value uncategorized transactions — they have the most impact on accuracy.

1. **Fetch top uncategorized expenses by amount.** Run two queries — one for transactions whose category is null, and one for transactions sitting in the catch-all `Uncategorized` group (e.g. `Other Expense`, the Plaid-fallback bucket). Both are functionally untriaged; merge the results and work the top 10 by amount. Amounts are signed, so `"sort": "amount"` puts the largest expenses first (`"-amount"` would put refunds first).

   ```json
   query { "detail": true, "is_uncategorized": true, "is_pending": false, "type": "expense", "period": "<period>", "limit": 10, "sort": "amount" }
   query { "detail": true, "group": "Uncategorized", "type": "expense", "period": "<period>", "limit": 10, "sort": "amount" }
   ```

   Pending charges are left out of the first query because most get a category when they post. Either query can come back empty; that doesn't mean the other will.

2. **Research each transaction** using the merchant research steps above. For each, determine:
   - What the merchant/party is
   - What category it belongs to
   - Whether it's likely to recur (and thus warrants a rule)

3. **Present findings as a batch.** Show a table with: description, amount, date, proposed party name, proposed category, and confidence level. Ask: "Any corrections before I apply these?"

4. **Apply fixes:**
   - For recurring merchants (appears more than once, or clearly a subscription/bill): create a rule
     ```json
     admin { "entity": "rule", "action": "preview", "description_pattern": "<pattern>", "set_category_name": "<category>", "set_party_name": "<party>" }
     ```
     Show match count. If confirmed, create it with the same fields plus the `token` the preview returned (a create without it, or with changed fields, is refused):
     ```json
     admin { "entity": "rule", "action": "create", "description_pattern": "<pattern>", "set_category_name": "<category>", "set_party_name": "<party>", "token": "<token from preview>" }
     ```
     Creating a rule also applies it to past transactions; `applied` in the response has the counts.
   - For one-offs: annotate the transaction ids from the detail rows. One call sets both category and party:
     ```json
     annotate { "action": "categorize", "transaction_ids": ["<transaction-id>"], "category_name": "<category>", "party_name": "<party>" }
     ```
   - To target by filter instead, preview first (use `start`/`end` to scope to the tidy period). Check the matched transactions, then send the same call with the returned `token` in place of `preview`. A filter write without the token is refused:
     ```json
     annotate { "action": "categorize", "filter": { "search": "<pattern>", "start": "<period-start>", "end": "<period-end>" }, "category_name": "<category>", "party_name": "<party>", "preview": true }
     annotate { "action": "categorize", "filter": { "search": "<pattern>", "start": "<period-start>", "end": "<period-end>" }, "category_name": "<category>", "party_name": "<party>", "token": "<token from preview>" }
     ```

### Phase 2: Audit top expense categories

Review the most populated expense categories for miscategorized or messy transactions.

5. **Fetch top 10 expense categories by amount:**
   ```json
   query { "by": ["category"], "type": "expense", "period": "<period>", "top": 10 }
   ```

6. **For each category, fetch top parties:**
   ```json
   query { "by": ["party"], "type": "expense", "category": "<category_name>", "period": "<period>", "top": 10 }
   ```

7. **Scan for issues** in each category:
   - **Miscategorized parties** — a party that clearly belongs in a different category (e.g. a grocery store in "Shopping")
   - **Messy/duplicate party names** — same merchant with different names (e.g. "AMAZON" and "Amazon.com")
   - **Generic names** — vague names like "PURCHASE" or "POS DEBIT" that should be resolved to real merchant names
   - Research unfamiliar parties using the merchant research steps above

8. **Present findings as a batch.** Show what you found: which parties look miscategorized, which names need cleanup, which are unidentifiable. Ask: "Any corrections before I apply these?"

9. **Apply fixes:**
   - For parties appearing more than once: create rules
   - For one-offs: annotate directly
   - For name cleanup: use `set_party` to fix the canonical name

   Use the same preview and token steps as in Phase 1.

### Phase 3: Clean up clusters

Use the built-in cluster detection to consolidate duplicate merchant names.

10. **Fetch top 10 clusters:**
    ```json
    query { "clusters": true, "top": 10 }
    ```
    Clusters group variant spellings/truncations of the same merchant. Focus on clusters where variants are clearly the same merchant — skip clusters where variants are different businesses. A shared first word is often all they have in common: Uber and Uber Eats, or Amazon and Prime Video, are separate services with separate categories, and the biggest clusters are often like this.

11. **For each actionable cluster:**
    - Research unknown merchants using the steps above
    - Check that variants share the same category — flag any that differ
    - Determine the best canonical name

12. **Present findings as a batch.** For each cluster show: proposed canonical name, variant names, count, suggested category. Ask: "Any corrections before I apply these?"

13. **Preview and create rules** for confirmed clusters:
    ```json
    admin { "entity": "rule", "action": "preview", "description_pattern": "<pattern>", "set_category_name": "<category>", "set_party_name": "<canonical_name>" }
    ```
    Show match count. If confirmed, create it with the same fields plus the preview's `token`:
    ```json
    admin { "entity": "rule", "action": "create", "description_pattern": "<pattern>", "set_category_name": "<category>", "set_party_name": "<canonical_name>", "token": "<token from preview>" }
    ```
    Creating a rule also applies it to past transactions; `applied` in the response has the counts.

### Phase 4: The user's own business as a merchant

When someone pays bills from a business account, the bank memo often carries their own company's name, and that name can end up as the merchant. The category is then a guess from the company's name: a medical supply firm's payments look like doctor visits. Only the user can say which company is theirs, so ask before changing anything.

14. **Look for candidates.** Fetch the biggest outgoing payees over a year, and the payments whose memos have a slot for the account holder's name:
    ```json
    query { "by": ["party"], "direction": "outflow", "period": "trailing_12m", "top": 50 }
    query { "detail": true, "search": "ACH PREP ORIGINTN | BUSINESS TO BUSINESS ACH | IND NAME: | INDN: | PAYPAL INST XFER | IAT PAYPAL", "direction": "outflow", "period": "trailing_12m", "limit": 50, "sort": "amount" }
    ```
    Read the bank memo (`raw`). A payee is a candidate when either is true:
    - **Sent by the company itself.** The same company is sender and receiver, or the memo names only that company: `ACH PREP ORIGINTN - ACME SUPPLY INC - FILE 12`, or `ORIG CO NAME:Acme Supply … CO ENTRY DESCR:Settlement … IND NAME:Acme Supply Inc`. The memo doesn't say who was paid.
    - **Someone else is named first.** The company sits in the account holder's slot and the real payee comes earlier: `BUSINESS TO BUSINESS ACH BANKCARD MTOT DISC 1234 ACME SUPPLY` was paid to Bankcard. The same company at the end of payments to several different payees is the strongest sign.

    These are not candidates:
    - Payment platforms and well-known merchants. `Jane Doe PURCHASE ST-A1B2C3 RENTREDI` ends in a platform, and a sender matching the receiver also happens on ordinary bills from Rocket Money or Toast.
    - `Zelle payment to <company>` and other transfers that name the company as the recipient. That may be a real move to the business account. Leave it alone.
    - A person's name, including the user's.

    No candidates: skip this phase and don't mention it.

15. **Ask first.** For each candidate, show the name, how many payments, the total, the current categories and one example memo. Ask: "Is <company> your own business?" Do nothing for a no or an unsure. For a yes on payments the company sent itself, also ask what they usually pay for (payroll, suppliers, rent passed on to owners). Suggest `Other Business` when it's a mix or they don't know.

16. **Fix the confirmed ones** with rules, using the preview and token steps from Phase 1. Check existing rules first (`admin { "entity": "rule", "action": "list", "search": "<company>" }`) and update one rather than adding a second.
    - Sent by the company itself: one rule on the fixed part of the memo (`ACH PREP ORIGINTN - <company>`, or `ORIG CO NAME:<company>` as the memo spells it), money out only, category only. The payee is unknown, so don't invent a party name.
      ```json
      admin { "entity": "rule", "action": "preview", "description_pattern": "ACH PREP ORIGINTN - <company>", "direction": "outflow", "set_category_name": "Other Business" }
      ```
    - Someone else named first: one rule per real payee that repeats. Match the payee's part of the memo, never the company name, which would catch every payee at once.
      ```json
      admin { "entity": "rule", "action": "preview", "description_pattern": "BUSINESS TO BUSINESS ACH <payee>", "direction": "outflow", "set_category_name": "<category>", "set_party_name": "<payee>" }
      ```
      Fix one-offs by transaction id.

    Read the preview's matches before creating. If it catches a transfer between the user's own accounts or an unrelated payment, narrow the pattern. Saving the rule fixes past payments too, and new payments follow it from then on.

17. **Say what changed.** Give the number of payments and the dollars that moved, and out of which categories. For payments the company sent itself, say the merchant name still shows the company, because the bank doesn't say who was paid.

### Wrap up

18. **Summarize** what was done: transactions categorized, rules created, party names cleaned up, clusters consolidated, own-business payments fixed.

19. **Report remaining work:**
    ```json
    query { "detail": true, "is_uncategorized": true, "is_pending": false, "period": "<period>", "limit": 1, "count": true }
    query { "detail": true, "category": "Other Expense", "period": "<period>", "limit": 1, "count": true }
    ```
    `matched` in each response is its total. Report the two added together; these two never overlap (`"group": "Uncategorized"` would count some transactions twice). If there's more to do, suggest running `/tidy` again.

## Arguments

`$ARGUMENTS` specifies the time period to tidy. Examples: "this month", "last 30 days", "last_90d". Defaults to `last_90d` if no argument is given.

## Tidy-specific format

Batch findings into tables for review — don't narrate each transaction individually. (General voice guidance lives in the system prompt.)
