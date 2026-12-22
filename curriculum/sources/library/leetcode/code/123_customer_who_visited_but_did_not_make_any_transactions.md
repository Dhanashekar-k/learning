# Customer Who Visited but Did Not Make Any Transactions

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/customer-who-visited-but-did-not-make-any-transactions
**Topics:** Database, SQL, Anti-Join, Aggregation, Pandas
**Main Pattern:** Anti-join (`LEFT JOIN … WHERE right IS NULL`) followed by `GROUP BY … COUNT(*)`
**CSV Position:** 123
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

**This is a database question, not an array question.** So "brute force versus optimal" does not
mean "nested loop versus hash map" — it means **row-by-row, correlated-subquery thinking versus
one grouped scan the engine can plan**. The deliverable is MySQL, plus the LeetCode pandas
variant of the same query.

We are given two tables:

```text
Visits                              Transactions
| Column      | Type |              | Column         | Type |
|-------------|------|              |----------------|------|
| visit_id    | int  | UNIQUE       | transaction_id | int  | UNIQUE
| customer_id | int  |              | visit_id       | int  |
                                    | amount         | int  |
```

Return two columns, `customer_id` and `count_no_trans`: for each customer who has at least one
visit during which they bought nothing, how many such empty-handed visits they made. Any row
order is accepted.

The details that actually decide whether the query is right:

- **The thing being counted is a *visit*, not a customer.** Customer 54 appears once in the
  output with `count_no_trans = 2`, because two of their three visits produced no transaction.
  A solution that counts *customers* — or that returns one row per empty visit — is answering a
  different question.
- **Customers who transacted on every visit must be ABSENT, not zero.** Customers 23 and 9 do
  not appear in the expected output at all. This kills the tempting "left join, group by, count
  how many were null" shape unless you add a `HAVING` filter, because that shape naturally
  produces a `0` row for everyone.
- **`visit_id` is unique in `Visits` but NOT unique in `Transactions`.** Visit 5 has three
  transaction rows in the official example. So the relationship is one-to-many and any join
  **fans out**: one visit can become several joined rows. Whether that fan-out corrupts your
  count is the single most interesting question in this problem.
- **A transaction is a transaction regardless of `amount`.** Nothing says `amount > 0`. A row
  with `amount = 0` still means the visit was not empty-handed, so `amount` never appears in the
  query.
- **`Transactions.visit_id` is not declared `NOT NULL` and is not a declared foreign key.** So in
  principle a transaction row can carry a NULL `visit_id`, or a `visit_id` that exists in no
  visit. Neither can happen in LeetCode's data, but one of them silently destroys the `NOT IN`
  rewrite (section 21), which is the main portable lesson in this file.
- **Output column names are fixed**: `customer_id` and `count_no_trans`, exactly. The grader
  checks names.

What makes it Easy: two tables, one join, one aggregate. What makes it worth a full write-up:
it is the canonical **anti-join** problem, there are three standard ways to write an anti-join,
one of them is quietly wrong in the presence of NULLs, and the aggregate on top has its own trap
where the obvious `COUNT` returns zero for every row.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the output shape and, critically, name the **unit of counting**: rows are customers,
   the count is over visits.
2. Say the absence requirement out loud — customers with no empty visits do not appear — because
   that is what separates the anti-join from the conditional aggregation.
3. Ask the one question that determines whether a plain join is safe: can one visit have several
   transactions.
4. Name the operator, then write it.

Something you could actually say:

> "So I need one row per customer, and the number I report is how many of *their visits* had no
> transactions at all. Two things stand out. First, a customer who transacted on every single
> visit shouldn't show up with a zero — they should be missing entirely, which means I want a
> filter, not just an aggregate. Second, `visit_id` is unique in `Visits` but it's clearly not
> unique in `Transactions` — visit 5 has three transactions in the sample — so if I join the
> tables naively I'll get three rows for that one visit. That fan-out is fine here as long as I
> only count rows that *failed* to match, because a failed match always produces exactly one
> NULL-padded row.
> So the shape is: left join `Visits` to `Transactions` on `visit_id`, keep only the rows where
> the transaction side came back NULL — that's an anti-join, it gives me exactly the visits with
> no transaction — then group by `customer_id` and `COUNT(*)`.
> One thing I'll be careful about: after that filter, `COUNT(t.transaction_id)` would return
> zero for every group, because `COUNT` of a column skips NULLs and every surviving
> `transaction_id` is NULL by construction. So it has to be `COUNT(*)`."

That last paragraph is the detail that shows you have actually run this query rather than
recognised its shape.

---

# 3. Clarifying Questions

- **Can one visit have multiple transactions?** The sample says yes (visit 5 has three), and
  `transaction_id` rather than `visit_id` is the unique column, so the schema permits it. This is
  the question that decides whether a join fans out and whether `COUNT(*)` over the joined result
  is meaningful.
- **Should a customer with zero empty-handed visits appear with `count_no_trans = 0`?** The
  expected output says no — they are omitted. Asking makes the distinction explicit and is the
  natural lead-in to why the conditional-aggregation rewrite needs a `HAVING`.
- **Can `Transactions.visit_id` be NULL, or reference a visit that does not exist?** Not
  excluded by the schema. The answer does not change the correct query, but it decides whether
  `NOT IN` is safe, which is worth surfacing.
- **Does `amount` matter — does a zero-amount or negative-amount transaction still count?**
  Nothing in the statement suggests filtering on `amount`, so no. Confirm rather than assume,
  because a business version of this question ("visits with no *purchase*") often does filter.
- **Can the same `customer_id` appear with several `visit_id`s?** Yes — that is the whole point,
  and it is why we group.
- **Is a particular row ordering required?** Stated: any order. So no `ORDER BY`; adding one is
  an unpaid sort.

Do not ask what a `LEFT JOIN` is, and do not ask whether the tables are indexed before you have
written a correct query.

**Which constraints actually decide the approach.** SQL problems hand you no `n <= 10^5` line,
so read the *shape* of the schema instead. Four facts settle everything:

1. **The output has one row per qualifying customer, and the measure is a count of visits.** So
   there is a `GROUP BY customer_id` and the aggregate counts rows of `Visits`, not of
   `Transactions`.
2. **"Did not make any transactions" is a negative existence test.** Relational algebra has one
   operator for that — the anti-semijoin — and SQL spells it three ways
   (`LEFT JOIN … IS NULL`, `NOT EXISTS`, `NOT IN`). Section 21 compares them.
3. **`Transactions.visit_id` is neither unique nor `NOT NULL`.** Non-unique creates the fan-out;
   nullable breaks `NOT IN`. Two separate hazards from one un-declared constraint.
4. **The qualifying rows must be filtered before grouping, not after counting.** That is what
   keeps all-transacting customers out of the result without a `HAVING` clause.

---

# 4. What Should I Notice?

### "visited without making any transactions"

This is a **negative existence test**, and negative existence is a different operator from
filtering. You are not looking for rows where something is false; you are looking for rows for
which *no* matching row exists in another table. That is an anti-join, and the moment you read
that phrase the query's skeleton is decided. The rest is choosing which of the three spellings
to use and what to aggregate on top.

### "the number of times they made these types of visits"

An aggregate — and note carefully what it aggregates. It counts *visits* per customer, not
transactions and not customers. So there is a `GROUP BY customer_id` sitting on top of the
anti-join, and the anti-join must therefore preserve one row per qualifying visit, not collapse
them.

### The expected output has three rows, not five

Five distinct customers exist (23, 9, 30, 54, 96) but only three appear. So the operation is
**filtering, not scoring**. If it were scoring, everyone would appear and two of them would show
zero. This distinction is the difference between an anti-join and a conditional aggregation —
both are writable, but only one gets the row set right without extra help.

### `transaction_id` is the unique column in `Transactions`, not `visit_id`

Three transactions share `visit_id = 5`. So a join multiplies rows. Ask immediately: does the
multiplication corrupt the answer? Here it does not, and the reason is precise and worth saying:
**a visit that matches nothing produces exactly one NULL-padded row, while a visit that matches
`k` transactions produces `k` rows, none of them NULL.** The filter keeps only the first kind, so
every surviving row corresponds to exactly one visit and `COUNT(*)` is exact. Any solution whose
correctness argument does *not* mention fan-out has not actually been checked.

### `COUNT` has two behaviours and only one of them works here

`COUNT(*)` counts rows; `COUNT(expr)` counts rows where `expr` is not NULL. After
`WHERE t.transaction_id IS NULL`, every surviving `transaction_id` is NULL by construction, so
`COUNT(t.transaction_id)` is **0 for every group**. It compiles, it runs, it returns the right
customers with entirely wrong numbers. This is verified explicitly in the test script rather than
asserted.

### In pandas, the default merge is the wrong one — again

`DataFrame.merge` defaults to `how="inner"`, which deletes precisely the unmatched visits that
this problem is about. The shortest thing you can type returns an empty answer.

---

# 5. Brute-Force Approach

## Intuition

Forget that joins and anti-joins exist. Walk `Visits` one row at a time. For each visit, go and
search the whole `Transactions` table for rows with that `visit_id`. If the search finds nothing,
credit one empty visit to that customer. At the end, report the tally.

In SQL that is a **correlated subquery per row**; in pandas it is a `for` loop over
`visits.iterrows()` with a fresh boolean mask over the entire `Transactions` frame each time.
They are the same idea with the same cost.

## Algorithm

1. Initialise an empty tally keyed by `customer_id`.
2. For each row `v` of `Visits`:
   1. Scan `Transactions` for rows with `visit_id = v.visit_id`.
   2. If the count is zero, increment the tally for `v.customer_id`.
3. Emit one row per key in the tally.

**Brute-force SQL** (the correlated-count version):

```sql
SELECT
    v.customer_id,
    COUNT(*) AS count_no_trans
FROM Visits AS v
WHERE (SELECT COUNT(*)
       FROM Transactions AS t
       WHERE t.visit_id = v.visit_id) = 0
GROUP BY v.customer_id;
```

There is a second, subtler inefficiency hiding in this version beyond the correlation itself:
`COUNT(*) = 0` asks the engine to count **all** matching transactions when the only thing we
need to know is whether there is at least one. For visit 5 it counts three rows to learn a fact
the first row already settled. `EXISTS` short-circuits on the first hit; `COUNT(*) = 0` cannot.

## Python Code

The pandas transliteration of the same row-by-row idea — `iterrows` is the `for each row of
Visits` loop, and the boolean mask is the correlated scan:

```python
import pandas as pd


def find_customers_brute(visits: pd.DataFrame,
                         transactions: pd.DataFrame) -> pd.DataFrame:
    counts = {}

    for _, visit in visits.iterrows():
        # One full re-scan of Transactions per visit: exactly the work a
        # correlated subquery does.
        matches = transactions[transactions["visit_id"] == visit["visit_id"]]

        if len(matches) == 0:
            customer = visit["customer_id"]
            counts[customer] = counts.get(customer, 0) + 1

    return pd.DataFrame(
        {"customer_id": list(counts.keys()),
         "count_no_trans": list(counts.values())},
        columns=["customer_id", "count_no_trans"],
    )
```

## Time Complexity

Let `V = |Visits|` and `T = |Transactions|`.

The pandas version runs `V` iterations, and each one builds a boolean mask over all `T`
transaction rows — `Θ(V · T)` element comparisons. On top of that, `iterrows` materialises a
fresh `Series` object per visit, which is slow by a large constant factor even before the
asymptotics matter, and it also coerces the row to a common dtype, which is a correctness hazard
in mixed-type frames.

The SQL version is the same order without an index: `V` correlated executions, each scanning `T`
rows, so `Θ(V · T)`. With an index on `Transactions(visit_id)` a good optimiser turns each
correlated execution into an index probe and the cost drops to `O(V log T)` — but that is the
optimiser rescuing you, not the query being good, and an optimiser that fails to decorrelate
leaves you at `Θ(V · T)`.

## Space Complexity

`Θ(distinct customers)` for the tally — at most `Θ(V)` — in both versions. The pandas loop
additionally holds one `T`-length boolean mask at a time, so the peak is `Θ(V + T)`. Neither
version builds any index or hash structure, which is exactly why neither can avoid re-scanning.

## Why This Approach Is Too Slow / Not Ideal

**The same question is asked from scratch `V` times.** "Does any transaction have `visit_id = X`?"
is answered by walking the entire `Transactions` table, once per visit, retaining nothing between
visits. With a million visits and a million transactions that is `10^12` comparisons — a query
that never returns, replacing one that takes seconds.

**It answers a stronger question than it needs.** `COUNT(*) = 0` computes the exact number of
matching transactions when a single bit — "any?" — would do. The work is proportional to the
fan-out, which can be arbitrarily large for a popular visit.

**It hides the aggregation decision inside Python.** The `counts` dictionary and the manual
`DataFrame` construction are places to get column names, dtypes and empty-input behaviour wrong.
When `Visits` is empty, `pd.DataFrame({...}, columns=[...])` with empty lists still needs the
explicit `columns=` argument or the frame comes back with no columns at all and the grader
rejects it.

**It scales with the wrong table.** The cost is driven by `T`, the table we only need a
membership test against. Any structure that answers membership in `O(1)` removes `T` from the
inner loop entirely — which is the whole idea of section 6.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The membership test. Every visit triggers a full scan of `Transactions` asking "is this
`visit_id` present?" — `V` independent linear searches over the same unchanged table. It is the
relational equivalent of calling `x in some_list` inside a loop, and it has the same fix.

And there is a second, quieter repetition: for a visit that *does* have transactions, the scan
keeps going after it has already found the answer. Three rows are examined for visit 5 to
establish a fact the first row proved.

## What information do I wish I had?

> "For any `visit_id`, I wish I could learn *whether any transaction references it* in `O(1)` —
> not how many, just whether — without touching the other transaction rows."

Three properties of that wish are worth separating, because they map onto three different parts
of the final query:

- **`O(1)` membership** asks for a lookup structure keyed by `visit_id`, built once.
- **"whether, not how many"** says the structure should be a *set*, and that the operation is a
  semijoin rather than a join — the fan-out is irrelevant to the question being asked.
- **And the visits that *fail* the test are the ones we keep.** That inverts the usual join: we
  want the misses, not the hits. An operator that keeps the misses is an **anti-join**.

There is a fourth requirement that the wish must not break, and it is the one people lose:
**the surviving rows must still be individual visits**, because the final answer counts them.
So the anti-join must not deduplicate by customer — customer 54 has to arrive as two separate
surviving rows so that `COUNT(*)` can find 2.

## What data structure or technique provides that?

**An anti-join, then a grouped aggregate.** SQL spells the anti-join three ways, and all three
compile to roughly the same plan. As clause fragments (the full queries are in sections 9 and
21):

```text
LEFT JOIN Transactions t ON v.visit_id = t.visit_id WHERE t.transaction_id IS NULL
WHERE NOT EXISTS (SELECT 1 FROM Transactions t WHERE t.visit_id = v.visit_id)
WHERE v.visit_id NOT IN (SELECT visit_id FROM Transactions)     -- unsafe, see section 21
```

Underneath, the engine's usual strategy is exactly the structure the wish asked for: read
`Transactions` once and build a hash table on `visit_id`, then stream `Visits` past it, probing
once per visit and keeping the probes that miss. That is one pass over each table — `O(V + T)`
expected — with the hash table holding at most `T` distinct keys.

The `GROUP BY` on top is the second hash structure: keyed by `customer_id`, incrementing a
counter per surviving row. One more pass, `O(V)`, since at most `V` rows can survive the filter.

In pandas, `merge(..., how="left")` builds the same hash table, `.isna()` selects the misses,
and `groupby(...).size()` is the second hash aggregate.

## What complexity does that remove?

- **Time: `Θ(V · T)` → `O(V + T)` expected.** The `V` independent scans collapse into one hash
  build plus `V` constant-time probes.
- **Fan-out work disappears from the decision.** The membership test is `O(1)` regardless of how
  many transactions a visit has; the brute force paid proportionally to the fan-out.
- **Space: `Θ(V)` → `Θ(V + T)`.** The hash table is new memory the brute force never allocated —
  the usual time-for-space trade, and the only thing the anti-join costs you.
- **The interpreter leaves the inner loop.** In pandas the win is not only asymptotic: `merge`
  and `groupby` run their inner work in compiled code, so the constant factor improves by roughly
  two orders of magnitude on top of the complexity change.

One thing the transformation does *not* change is the answer's shape, and that is worth checking
deliberately: the anti-join preserves one row per qualifying visit, so the `COUNT(*)` on top
still counts visits, and customers with nothing to count still produce no group at all. The
optimisation is semantics-preserving in both directions, which is not true of the conditional
aggregation rewrite in section 21 — that one changes the row set and needs a `HAVING` to change
it back.

---

# 7. Optimal Approach

## Core Idea

`Visits LEFT JOIN Transactions ON visit_id`, keep only the rows where the transaction side came
back NULL (those are exactly the visits with no transaction), then `GROUP BY customer_id` and
`COUNT(*)`.

## Why This Works

The problem's two clauses map one-to-one onto the two operators:

- *"visited without making any transactions"* → the anti-join filter, which selects visits with
  no matching transaction row.
- *"the number of times"* → `COUNT(*)` over the surviving rows, grouped by customer.

And the "customers with no empty visits must be absent" requirement is satisfied **for free**,
not by an extra filter: such a customer contributes zero surviving rows, so `GROUP BY` never
creates a group for them. Groups only exist where rows exist. That is the strongest argument for
this shape over the conditional aggregation in section 21, which has to bolt a `HAVING` on to
get the same row set.

## Invariant

After the `WHERE t.transaction_id IS NULL` filter and before the grouping, **the intermediate
result contains exactly one row per visit that has no transaction, and nothing else.**

That single sentence is the correctness argument, and it rests on the fan-out analysis:

- A visit with `k >= 1` matching transactions produces exactly `k` joined rows, and in every one
  of them `t.transaction_id` is a real, non-NULL value (it is the unique key of `Transactions`).
  So all `k` rows are removed by the filter — the fan-out is eliminated wholesale, and it cannot
  leak a partial match through.
- A visit with no matching transaction produces exactly one NULL-padded row, which survives.
- Therefore surviving rows and empty-handed visits are in bijection, so `COUNT(*)` per
  `customer_id` counts visits, exactly as required, regardless of how lopsided the fan-out is.

Two consequences worth being able to state:

- `SUM(count_no_trans)` over the output equals the number of visits with no transaction, which is
  a cheap end-to-end assertion you can run on any data.
- The choice of column to test for NULL matters: it must be one that can only be NULL *because
  of the padding*. `t.transaction_id` is the primary key of `Transactions`, so it is safe.
  `t.amount` is not — a real transaction could have a NULL amount, and testing it would
  misclassify that visit as empty-handed.

---

# 8. Step-by-Step Optimal Algorithm

1. Start from `Visits` and alias it `v`. It is the driving table because the output counts its
   rows.
2. `LEFT JOIN Transactions AS t ON v.visit_id = t.visit_id`. Left, because the rows we care
   about are precisely the ones an inner join would delete.
3. `WHERE t.transaction_id IS NULL` — keep only the NULL-padded rows. Test the *primary key* of
   the right table, not a nullable data column.
4. `GROUP BY v.customer_id`.
5. Select `v.customer_id` and `COUNT(*) AS count_no_trans`. `COUNT(*)`, not
   `COUNT(t.transaction_id)`, which would be 0 everywhere after step 3.
6. Do not add `HAVING` — the filter in step 3 has already removed every customer who has nothing
   to report.
7. Do not add `ORDER BY` — any order is accepted.

The pandas translation, step for step:

1. `visits.merge(transactions, on="visit_id", how="left")` — steps 1 and 2. `how="left"` is the
   only non-default argument and the only place this can silently go wrong.
2. `merged[merged["transaction_id"].isna()]` — step 3. Use `.isna()`, not `== None` and not
   `== np.nan`; NaN compares unequal to everything including itself.
3. `.groupby("customer_id", as_index=False).size()` — steps 4 and 5. `size()` counts **rows**,
   which is the `COUNT(*)` semantic; `count()` would count non-null values per column, which is
   the `COUNT(expr)` semantic and the same trap in a different language.
4. `.rename(columns={"size": "count_no_trans"})` — the output column name the grader wants.

---

# 9. Optimal Python Solution

**MySQL — the primary deliverable:**

```sql
SELECT
    v.customer_id,
    COUNT(*) AS count_no_trans
FROM Visits AS v
LEFT JOIN Transactions AS t
    ON v.visit_id = t.visit_id
WHERE t.transaction_id IS NULL
GROUP BY v.customer_id;
```

`LEFT JOIN` is short for `LEFT OUTER JOIN`; the `OUTER` is optional and adds nothing. The
aliases are not strictly required — `customer_id` and `transaction_id` are unambiguous — but
`visit_id` exists in both tables, so qualifying it is mandatory and qualifying everything is the
consistent choice. Under MySQL's `ONLY_FULL_GROUP_BY` (the default since 5.7) selecting
`v.customer_id` is legal precisely because it is the grouping key.

**Pandas — the LeetCode Python 3 variant:**

```python
import pandas as pd


def find_customers(visits: pd.DataFrame,
                   transactions: pd.DataFrame) -> pd.DataFrame:
    merged = visits.merge(transactions, on="visit_id", how="left")

    # A visit that matched nothing is the one row where transaction_id is NaN.
    # A visit with k transactions produced k rows, none of them NaN, so the
    # filter removes all of them at once.
    no_transaction = merged[merged["transaction_id"].isna()]

    result = (no_transaction
              .groupby("customer_id", as_index=False)
              .size()
              .rename(columns={"size": "count_no_trans"}))

    return result
```

Three details carry the translation:

- `how="left"` overrides `merge`'s default of `"inner"` and is the character-for-character
  equivalent of the `LEFT` keyword.
- After a left merge, `transaction_id` comes back as **float64**, not int64, because int64
  cannot represent NaN. That is why the test is `.isna()` and why you should not compare the
  column to an integer sentinel.
- `groupby(..., as_index=False).size()` returns a DataFrame with columns `["customer_id",
  "size"]`; the `rename` supplies the required output name. Using `.count()` here instead of
  `.size()` reproduces the `COUNT(transaction_id)` bug exactly.

---

# 10. Optimal Complexity

## Time Complexity

Let `V = |Visits|`, `T = |Transactions|`, and `M` the number of matching `(visit, transaction)`
pairs (`M <= T`, with equality when every transaction points at a real visit).

**Hash anti-join: `O(V + T)` expected.** The engine reads `Transactions` once, hashing each
`visit_id` — `T` inserts. Then it reads `Visits` once, probing with each `visit_id` — `V`
lookups. Each insert and probe is `O(1)` expected, so `O(V + T)` expected. As with any hash
structure the bound is expected, not worst case: adversarial key collisions degrade it, and if
the hash table exceeds MySQL's `join_buffer_size` the build side is processed in chunks, which
multiplies the probe side by the number of chunks.

**The `LEFT JOIN` form materialises more rows than the anti-join needs.** Its intermediate has
`M + (number of unmatched visits)` rows — up to `T + V` — and the filter then throws the `M`
matched ones away. `NOT EXISTS` lets the planner use a true anti-semijoin that stops at the first
match per visit and never materialises the fan-out. Same complexity class; on data with heavy
fan-out (one visit with a million transactions) the constant factor differs a lot, which is the
practical argument for `NOT EXISTS` at scale.

**Grouping: `O(V)`.** At most `V` rows survive the filter, and each contributes one hash-table
increment keyed by `customer_id`.

**With an index on `Transactions(visit_id)`: `O(V log T)`.** The engine can skip the hash build
and do one B-tree descent per visit. Cheaper in memory, and the better plan when `V` is small
relative to `T`. **With no index and no hash join**, a block nested-loop degenerates toward
`O(V · T / B)` where `B` is how many rows fit the join buffer — the brute force with a
constant-factor discount, and the reason `CREATE INDEX idx_txn_visit ON Transactions(visit_id)`
is the first thing to do at scale.

The pandas version is `O(V + T)` expected for the merge plus `O(V)` for the group, all in
compiled code.

## Space Complexity

**`Θ(T)`** for the hash build side, plus **`Θ(V)`** for the join intermediate and the group
table — so `Θ(V + T)`. The indexed nested-loop plan uses `Θ(1)` auxiliary beyond the on-disk
index, plus the group hash.

Pandas materialises the entire merged frame, which is up to `M + V` rows *wider* than `Visits`
by the `transaction_id` and `amount` columns, both of which are discarded. On a wide
`Transactions` table you would select only `visit_id` before merging.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, with a straightforward argument.** Every row of `Visits`
could be an answer row, so all `V` must be read. Every row of `Transactions` could be the one
that disqualifies some visit, so skipping one risks reporting a visit that was not actually
empty-handed — all `T` must be read. That gives an **Ω(V + T)** lower bound, and the hash
anti-join achieves `O(V + T)` expected. No sub-linear method exists.

**Space is not forced.** The indexed nested-loop plan uses no hash table for the join, so `Θ(T)`
is a property of the plan the engine picks, not of the query text. The `Θ(distinct customers)`
group table is unavoidable for any single-pass grouping, but a sort-based group-by would trade it
for `O(V log V)` time — a real alternative that engines do pick when memory is tight.

So the honest statement: **this is the standard interview-optimal solution.** It is
asymptotically optimal in time; its space depends on the plan; and among the three anti-join
spellings, `NOT EXISTS` is the one most likely to get the tightest plan, while `LEFT JOIN … IS
NULL` is the most widely recognised and reads most directly as "the rows the join lost".

---

# 12. Correctness Reasoning

**Every empty-handed visit survives the filter.** A visit with no matching transaction produces
exactly one row in the left join, NULL-extended on the right. `t.transaction_id` is therefore
NULL, so `WHERE t.transaction_id IS NULL` keeps it. No empty-handed visit can be lost.

**No visit with a transaction survives.** Such a visit produces one row per matching transaction,
and in each of those rows `t.transaction_id` holds an actual value — it is the unique key of
`Transactions`, so it is present on every real row. Every one of those rows fails the filter.
Crucially, this holds for *all* `k` of the fanned-out rows simultaneously, so there is no way for
a partially-matched visit to leak one row through.

**The surviving rows are in bijection with empty-handed visits.** Combining the two paragraphs
above: exactly one surviving row per empty-handed visit, and none otherwise. That is what makes
`COUNT(*)` count *visits* despite the join having multiplied rows elsewhere in the intermediate.

**The counts are attributed to the right customer.** `customer_id` comes from `v`, the preserved
side, and is never touched by the NULL-extension — only right-hand columns are padded. So each
surviving row carries the correct customer.

**Customers with no empty-handed visits are absent, not zero.** They contribute no surviving
rows, and `GROUP BY` creates a group only where at least one row exists. This is why no `HAVING`
is needed. (Verified: on data where every visit transacted, the query returns zero rows, and so
does the pandas version.)

**NULLs cannot create a false match.** If `Transactions.visit_id` were NULL, `v.visit_id = NULL`
evaluates to UNKNOWN, not TRUE, so that transaction row joins to nothing and simply does not
participate. The left join is unaffected. This is exactly the case that breaks `NOT IN`
(section 21), and the difference is that the left join never compares a value *against a set*,
so there is no place for three-valued logic to bite.

**Orphan transactions are ignored.** A transaction whose `visit_id` matches no visit is a
right-hand row that matched nothing; a left join never emits those. It cannot invent a customer.

**The pandas version computes the same thing.** `merge(..., how="left")` implements the same
operator, `.isna()` implements `IS NULL`, and `groupby(...).size()` implements `COUNT(*)`. The
verification does not take this on faith: it runs the SQL under SQLite and the pandas code
against real DataFrames on the official example, on eight hand-built edge cases, and on 600
randomised table pairs containing orphan transactions, heavy fan-out, duplicate customers and
empty tables — cross-checking optimal against the correlated-subquery brute force every time.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Customer transacted on every visit | Customers 23 and 9 in the official data | Returning them with `count_no_trans = 0` — what conditional aggregation does without a `HAVING` | They contribute no surviving rows, so `GROUP BY` never creates a group; they are absent |
| One visit with many transactions (fan-out) | Visit 5 has transactions 2, 3 and 9 | Counting joined rows instead of visits, so the customer's total is inflated | All `k` fanned-out rows have non-NULL `transaction_id` and are removed together; only unmatched visits survive, one row each |
| Same customer, several empty visits | Customer 54 visits 7 and 8 | Returning two rows for customer 54, or collapsing to `1` with `DISTINCT` | `GROUP BY customer_id` merges them into one row with `COUNT(*) = 2` |
| `Transactions` empty | Any visits, no transactions | `merge` on an empty right frame producing zero rows or a dtype error; an `INNER JOIN` returning nothing | Every visit is NULL-padded and counted; the result covers every customer |
| `Visits` empty | Transactions exist, no visits | Driving from `Transactions`, or crashing on an empty group-by | Zero output rows — a left join with an empty left side is empty, and there is nothing to group |
| Orphan transaction (`visit_id` not in `Visits`) | `Transactions(1, 999, 3)` | A `RIGHT JOIN` or full-outer emulation inventing a customer-less row | Unmatched right rows are never emitted by a left join; the orphan vanishes |
| `Transactions.visit_id` is NULL | `Transactions(99, NULL, 5)` | `NOT IN` returns **zero rows** for the whole query (see §21) | `visit_id = NULL` is UNKNOWN, so that row joins to nothing; the left join is unaffected |
| Transaction with `amount = 0` | `Transactions(1, 1, 0)` | Filtering on `amount > 0` and reclassifying the visit as empty-handed | `amount` never appears in the query; the visit matched, so it is excluded |

---

# 14. Dry Run the Optimal Solution

Official example.

```text
Visits                          Transactions
visit_id  customer_id           transaction_id  visit_id  amount
1         23                    2               5         310
2         9                     3               5         300
4         30                    9               5         200
5         54                    12              1         910
6         96                    13              2         970
7         54
8         54
```

**Step 1 — the left join.** Seven visits become nine rows, because visit 5 matches three
transactions:

| visit_id | customer_id | transaction_id | survives `IS NULL`? |
| -------: | ----------: | -------------: | ------------------- |
| 1 | 23 | 12 | no |
| 2 | 9 | 13 | no |
| 4 | 30 | **NULL** | **yes** |
| 5 | 54 | 2 | no |
| 5 | 54 | 3 | no — same visit, second fanned-out row |
| 5 | 54 | 9 | no — third fanned-out row |
| 6 | 96 | **NULL** | **yes** |
| 7 | 54 | **NULL** | **yes** |
| 8 | 54 | **NULL** | **yes** |

**Step 2 — the filter** keeps four rows: visits 4, 6, 7, 8, belonging to customers 30, 96, 54, 54.

**Step 3 — group and count:**

| group | rows | `COUNT(*)` |
| ----- | ---- | ---------: |
| customer 30 | visit 4 | 1 |
| customer 54 | visits 7, 8 | 2 |
| customer 96 | visit 6 | 1 |

Final result, matching the official output (any order):

| customer_id | count_no_trans |
| ----------- | -------------- |
| 54 | 2 |
| 30 | 1 |
| 96 | 1 |

Four things to read off this trace. The nine-row intermediate is the fan-out, and rows 4–6 show
why it is harmless: they are removed as a block. Customers 23 and 9 disappear at step 2 and never
reach the grouping — that is the "absent, not zero" requirement being satisfied by the filter
rather than by a `HAVING`. Customer 54 arrives at the grouping as two rows and leaves as one,
which is the aggregation doing its job. And `COUNT(t.transaction_id)` on this same intermediate
would return 0, 0, 0 — every value in that column is NULL by construction.

---

# 15. How I Would Explain This While Coding

> "I'm driving from `Visits`, because the output counts visits and the qualifying rows are
> visits. So `FROM Visits v LEFT JOIN Transactions t ON v.visit_id = t.visit_id`.
> The left join is deliberate — the rows I actually want are exactly the ones an inner join would
> throw away, so I keep them and then select for them.
> Then `WHERE t.transaction_id IS NULL`. I'm testing `transaction_id` specifically because it's
> the primary key of `Transactions`, so it can only be NULL if the padding put it there. If I
> tested `t.amount` I'd also catch real transactions that happen to have a null amount, which is
> a different and wrong set of rows.
> Before I go further, let me check the fan-out, because `visit_id` isn't unique in
> `Transactions` — visit 5 has three rows. A visit with three transactions produces three joined
> rows, and all three have a real `transaction_id`, so the filter drops all of them together. A
> visit with none produces exactly one padded row. So after the filter I have exactly one row per
> empty-handed visit, which means counting rows is the same as counting visits.
> Then `GROUP BY v.customer_id` and `COUNT(*)`. It has to be `COUNT(*)` and not
> `COUNT(t.transaction_id)` — every surviving `transaction_id` is NULL by construction, and
> `COUNT` of a column skips NULLs, so that version would give me the right customers with zero
> next to all of them.
> And I don't need a `HAVING`: a customer who transacted on every visit has no surviving rows at
> all, so no group gets created for them. They're absent, which is what the expected output wants.
> In pandas it's the same three moves: merge with `how='left'` — the default is inner, so that
> argument is doing real work — filter on `.isna()`, then `groupby(...).size()`. `size` counts
> rows, `count` counts non-nulls, so `size` is the `COUNT(*)` of pandas."

---

# 16. How I Should Code It in an Interview

1. **Write `FROM Visits AS v` first** and say why: the output counts visits, so `Visits` is the
   preserved side. Choosing the driving table is the only structural decision here.
2. **Write the join with its predicate in one motion**:
   `LEFT JOIN Transactions AS t ON v.visit_id = t.visit_id`. Join type, table, predicate — in
   that order, so the predicate is never left off.
3. **Write the filter next, and name the column deliberately**: `WHERE t.transaction_id IS NULL`.
   Say out loud that you are testing the right table's primary key.
4. **Then `GROUP BY v.customer_id`** — the customer, not the visit.
5. **Write the select list last**, reading the required names off the statement:
   `v.customer_id, COUNT(*) AS count_no_trans`.
6. Stop. No `HAVING`, no `ORDER BY`, no `DISTINCT`.

Order-of-operations traps that actually bite here:

> **`WHERE` runs after the join, and here that is the point — but only for this column.** The
> generic left-join warning is "never filter on a right-hand column in `WHERE`, it demotes the
> join to an inner join". This query deliberately does exactly that, because `IS NULL` selects
> the padded rows rather than removing them. Know which one you are doing. `WHERE t.amount > 0`
> would be the bug; `WHERE t.transaction_id IS NULL` is the anti-join.

> **`COUNT(*)`, never `COUNT(t.<anything from the right side>)`.** After the filter, every
> right-side column is NULL, and `COUNT(expr)` skips NULLs, so you get 0 for every customer.
> `COUNT(v.visit_id)` also works, since `visit_id` is never NULL on the left side — but `COUNT(*)`
> says what you mean.

> **Filter before you group, not after you count.** Filtering first makes the "absent, not zero"
> requirement automatic. If you group first and filter with `HAVING`, you are relying on the
> `HAVING` to remove the zero rows, and forgetting it is a silent wrong answer.

> **Group by `customer_id`, not `visit_id`.** Grouping by `visit_id` returns one row per empty
> visit with `count_no_trans = 1` everywhere — plausible-looking output, wrong shape.

> **In pandas, type `how="left"` in the same keystroke sequence as `on="visit_id"`.** The default
> is `"inner"`, which deletes exactly the rows this problem is about, and returns an empty frame.

> **In pandas, use `.size()` not `.count()`, and `.isna()` not `== None`.** Those two pairs are
> the same two traps as `COUNT(*)` vs `COUNT(expr)` and `IS NULL` vs `= NULL`, transplanted into
> another language.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
Visits:       (1,23) (2,9) (4,30) (5,54) (6,96) (7,54) (8,54)
Transactions: (2,5,310) (3,5,300) (9,5,200) (12,1,910) (13,2,970)
Expected: (54,2) (30,1) (96,1)
The official example, and it tests four things at once: the fan-out on visit 5 must not inflate
anything, customers 23 and 9 must be absent rather than 0, customer 54's two empty visits must
merge into a single row with 2, and grouping must be by customer rather than by visit.
```

```text
Visits:       (1,7) (2,8)
Transactions: (1,1,10) (2,2,20)
Expected: (no rows)
Everyone transacted on every visit. Catches conditional aggregation without a HAVING (which
returns 7->0 and 8->0), and catches any solution that emits a row per customer unconditionally.
```

```text
Visits:       (1,7) (2,7) (3,8)
Transactions: (empty)
Expected: (7,2) (8,1)
Nobody transacted at all. Catches an INNER JOIN outright, and in pandas catches a merge that
misbehaves on an empty right frame or loses the transaction_id column entirely.
```

```text
Visits:       (1,5)
Transactions: (1,999,3)
Expected: (5,1)
An orphan transaction pointing at a visit that does not exist. Catches driving from
Transactions, and catches a full-outer-join emulation that invents a row.
```

```text
Visits:       (1,23) (2,9) (4,30) (5,54) (6,96) (7,54) (8,54)
Transactions: official five, plus (99, NULL, 5)
Expected: (54,2) (30,1) (96,1)  -- unchanged
A NULL visit_id in Transactions. The LEFT JOIN and NOT EXISTS versions are unaffected; the
NOT IN version returns ZERO ROWS. This is the test that separates the three anti-join
spellings, and it is the reason to prefer the first two.
```

```text
Visits:       (1,5)
Transactions: (1,1,0)
Expected: (no rows)
A zero-amount transaction still counts as a transaction. Catches any stray "amount > 0" filter
imported from a similar-looking business question.
```

The invariant worth asserting on all of them: `SUM(count_no_trans)` must equal the number of
visits whose `visit_id` appears nowhere in `Transactions`. That single number catches fan-out
inflation (too high) and an inner join (too low) without eyeballing any rows.

---

# 18. Common Interview Mistakes

- **Using `INNER JOIN`** (or a bare `JOIN`). It keeps exactly the visits you want to discard and
  discards exactly the ones you want. In pandas, omitting `how="left"` is the same bug delivered
  by a library default.
- **`COUNT(t.transaction_id)` instead of `COUNT(*)`.** Returns the right customers with `0` next
  to every one of them, because `COUNT(expr)` skips NULLs and the filter guaranteed they are all
  NULL. Runs clean, looks structured, entirely wrong.
- **Using `NOT IN` against a nullable column.** Correct on LeetCode's data, silently returns the
  empty set the moment any `Transactions.visit_id` is NULL. See section 21.
- **Testing `t.amount IS NULL` or `t.visit_id IS NULL` instead of the right table's primary
  key.** `amount` is nullable data, so a real transaction with a NULL amount would be
  misclassified as "no transaction".
- **Grouping by `visit_id` instead of `customer_id`**, producing one row per empty visit with a
  count of 1 each.
- **Conditional aggregation without `HAVING`**, which returns every customer including those with
  `count_no_trans = 0`. Those rows must not be there.
- **Adding `DISTINCT` "to be safe".** It hides the fan-out question instead of answering it, and
  `COUNT(DISTINCT ...)` on the surviving NULL column is another way to get zeros.
- **Filtering on `amount > 0`.** Nothing in the statement supports it, and it changes the answer
  when a transaction has amount 0.
- **Adding `ORDER BY`** because it looks tidier. Any order is accepted; the sort is unpaid work.
- **In pandas: `.count()` instead of `.size()`**, or `merged["transaction_id"] == None` instead
  of `.isna()`. NaN is not equal to anything, including itself, so the comparison silently
  selects nothing.
- **Forgetting to rename `size` to `count_no_trans`.** The grader checks column names, and this
  is the most common way to fail a query that is otherwise perfectly correct.
- **Not mentioning the fan-out at all.** Even if the query is right, a correctness argument that
  never addresses "one visit, three transaction rows" has not really been made.

---

# 19. Pattern Recognition

## Main Pattern

**Anti-join, then aggregate.** Find the rows of one table that have *no* partner in another, then
group and count them. In SQL: `LEFT JOIN … WHERE right_primary_key IS NULL`, or `NOT EXISTS`.

## What clues should make me think of it?

- **A negative existence phrase in the requirement**: "who never ordered", "with no matching
  record", "did not make any transactions", "products that were never sold". Any of these is an
  anti-join, full stop.
- **The output row count is smaller than the driving table's distinct keys.** If the answer omits
  entities rather than showing them with a zero, you are filtering, not scoring — and filtering
  before the aggregate is what produces omissions for free.
- **A count sits on top of the existence test.** "How many times" plus "no matching row" is
  exactly this two-operator shape: anti-join then `GROUP BY`.
- **The join key is unique on the driving side and non-unique on the other.** That is the
  one-to-many shape, and it means you must reason about fan-out before trusting any `COUNT`.

## When should I NOT use this pattern?

- **When you want the matched rows.** Then it is an ordinary inner join, and a left join "to be
  safe" changes the answer.
- **When every entity must appear, including with a zero.** Then you want conditional
  aggregation over a left join — `SUM(CASE WHEN … END)` — with no `HAVING`. That is the
  complementary problem, and it is one small edit away from this one, which is exactly why the
  two get confused.
- **When you need something *about* the missing partner** — the most recent one, the largest
  amount. Anti-joins only answer "is there any?"; correlated aggregates or window functions
  answer "which one".
- **When the "no matching row" condition also depends on the matching rows' values** ("customers
  with no order over $100"). That is not an anti-join on the whole table but an anti-join against
  a filtered subquery, and putting the value filter in the wrong clause silently changes the
  meaning.

## Related pattern

**Problem 88 in this repo — *Combine Two Tables*** — is the same `LEFT JOIN` with the opposite
intent: it keeps the NULL-padded rows *and* the matched ones, whereas this problem keeps only the
padded ones. Reading them side by side is the cleanest way to internalise that
`WHERE right IS NULL` is not "a filter that broke my left join" but a deliberate operator.
**Problem 67 — *Monthly Transactions I*** is the aggregation half of the same toolkit:
conditional aggregation over a `GROUP BY`, where the thing to avoid is losing groups that should
have shown a zero. Between the three: 88 loses no rows, 67 loses no groups, and this one loses
rows *on purpose* — and knowing which of those three the question wants is most of SQL interview
skill.

---

# 20. Interview Follow-Ups

**"Now include customers who always transacted, showing 0."**
That flips the pattern: keep the left join, drop the `WHERE`, and use conditional aggregation —
`SUM(CASE WHEN t.transaction_id IS NULL THEN 1 ELSE 0 END)` grouped by `customer_id`, with no
`HAVING`. Every customer survives because no row was filtered. This is the exact query in
section 21 minus its `HAVING`, which makes the pair a nice demonstration that the `HAVING` is
what encodes "absent, not zero".

**"Also report the total amount they *did* spend on their other visits."**
Two different aggregates over two different row sets, so do them separately and join:
one derived table for the empty-visit count (this query), one for
`SUM(amount) GROUP BY customer_id`, then `LEFT JOIN` on `customer_id`. Do not try to compute
both from a single left join — the fan-out that is harmless here would inflate the `SUM` once
per transaction row.

**"Write it without `LEFT JOIN`."**
`NOT EXISTS`, section 21. Then say why you would not use `NOT IN`.

**"Make it fast on 50 million visits."**
`CREATE INDEX idx_txn_visit ON Transactions(visit_id)` so the anti-join can use an index rather
than a hash build, and `CREATE INDEX idx_visits_customer ON Visits(customer_id)` if the grouping
becomes the bottleneck. Then check the plan with `EXPLAIN`: if you see a block nested-loop join
you want to know why before tuning anything else. Prefer `NOT EXISTS` at this size, so the
planner can short-circuit per visit instead of materialising the fan-out.

**"What if `Transactions` is huge but only a few visits have any?"**
The anti-join is still `O(V + T)`, but you can shrink the build side with
`SELECT DISTINCT visit_id FROM Transactions` as the probe target — fewer hash entries, at the
cost of one extra aggregation pass. Whether that wins is a data question; measure it.

**"What changes in PostgreSQL or SQLite?"**
Nothing in this query — it is plain ANSI SQL, and the verification for this file runs the exact
same statement text under SQLite. What differs across engines is `NOT IN` *performance*
(PostgreSQL historically plans it much worse than `NOT EXISTS`) and NULL-safe equality syntax
(`<=>` in MySQL, `IS NOT DISTINCT FROM` in PostgreSQL, `IS` in SQLite). The NULL *semantics* of
`NOT IN` are identical everywhere, because they are in the standard.

**"What if a visit could belong to several customers?"**
It cannot here — `visit_id` is unique in `Visits`, so each visit has exactly one customer. If it
could, `Visits` would fan out too, and you would need to decide whether a shared empty visit
counts once per customer or once overall before writing anything.

---

# 21. Alternative Optimal Approach

There are three standard spellings of an anti-join, plus a fourth shape that is not an anti-join
at all. This is the substance of the problem, so all four are worth knowing precisely.

## (a) `NOT EXISTS` — the one to prefer at scale

```sql
SELECT
    v.customer_id,
    COUNT(*) AS count_no_trans
FROM Visits AS v
WHERE NOT EXISTS (
    SELECT 1
    FROM Transactions AS t
    WHERE t.visit_id = v.visit_id
)
GROUP BY v.customer_id;
```

Semantically identical to the `LEFT JOIN` version, and usually planned as a hash anti-semijoin —
the same `O(V + T)` expected, but it **stops at the first matching transaction per visit** and
never materialises the fanned-out rows that the `LEFT JOIN` version builds and then discards.

It is also **completely NULL-safe**, and for a reason worth internalising: `EXISTS` asks whether
the subquery produced any row, which is a two-valued question. If `t.visit_id` is NULL, the
predicate `t.visit_id = v.visit_id` is UNKNOWN, the row is not returned, and `EXISTS` correctly
reports "nothing matched". There is no place for three-valued logic to leak out.

The `SELECT 1` is conventional; `SELECT *` compiles to the same plan, because `EXISTS` never
evaluates the select list.

## (b) `NOT IN` — correct here, and a landmine in general

```sql
SELECT
    v.customer_id,
    COUNT(*) AS count_no_trans
FROM Visits AS v
WHERE v.visit_id NOT IN (SELECT t.visit_id FROM Transactions AS t)
GROUP BY v.customer_id;
```

This passes LeetCode. It is still the wrong habit, and here is exactly why.

`x NOT IN (S)` is defined as `NOT (x = s1 OR x = s2 OR …)`. If any `si` is NULL, that comparison
is UNKNOWN rather than FALSE. So the `OR` chain becomes `FALSE OR … OR UNKNOWN` = **UNKNOWN**,
and `NOT UNKNOWN` is **UNKNOWN** — which is not TRUE, so the row is filtered out. One NULL
anywhere in the subquery's output makes `NOT IN` reject **every** row, and the query returns the
empty set.

The verification pins this down rather than describing it. With the official data plus a single
extra row `Transactions(99, NULL, 5)`:

| Query | Result |
| ----- | ------ |
| `LEFT JOIN … IS NULL` | `(54,2) (30,1) (96,1)` — correct |
| `NOT EXISTS` | `(54,2) (30,1) (96,1)` — correct |
| correlated `COUNT(*) = 0` | `(54,2) (30,1) (96,1)` — correct |
| **`NOT IN`** | **no rows at all** |

No error, no warning, no partial result — the answer simply becomes empty. And the failure is
*non-local*: one bad row in a table you may not own silently empties a report. If you must use
`NOT IN`, you have to write `WHERE t.visit_id IS NOT NULL` inside the subquery, at which point
`NOT EXISTS` is shorter and needs no such guard.

The useful lesson is not "avoid `NOT IN`" but the sharper one: **`NOT IN` compares a value
against a set, and set membership under three-valued logic does not mean what you expect.
`NOT EXISTS` and `LEFT JOIN … IS NULL` never make that comparison, so there is nothing to get
wrong.**

## (c) The comparison, at a glance

| | NULL-safe | Avoids fan-out | Reads as "the misses" | Notes |
| --- | --- | --- | --- | --- |
| `LEFT JOIN … WHERE pk IS NULL` | yes | no — builds then discards matched rows | yes, once you know the idiom | Most recognisable; must test the right table's **primary key** |
| `NOT EXISTS` | yes | yes — short-circuits per row | most directly | Best default; correlated but decorrelated by every serious planner |
| `NOT IN` | **no** | yes | yes | Only safe if the subquery column is provably `NOT NULL` |

## (d) Conditional aggregation — a different shape, not an anti-join

```sql
SELECT
    v.customer_id,
    SUM(CASE WHEN t.transaction_id IS NULL THEN 1 ELSE 0 END) AS count_no_trans
FROM Visits AS v
LEFT JOIN Transactions AS t
    ON v.visit_id = t.visit_id
GROUP BY v.customer_id
HAVING SUM(CASE WHEN t.transaction_id IS NULL THEN 1 ELSE 0 END) > 0;
```

This scores every customer and then filters the score, instead of filtering the rows and then
scoring. It produces the same output — verified on the official example and on all 600
randomised cases — but it is strictly more fragile:

- The `HAVING` is load-bearing. Drop it and every customer appears, including with `0`. The
  anti-join version cannot make that mistake, because there is nothing to drop.
- The `CASE` expression is repeated in two places, so a change to one and not the other is a
  silent wrong answer. (MySQL lets you write `HAVING count_no_trans > 0` referring to the alias,
  which helps; the standard does not.)
- It aggregates over the fanned-out intermediate, so it is doing more work per group.

It earns its place for the follow-up in section 20 ("show zeros too"), where dropping the
`HAVING` is exactly the right edit. As the primary answer it is the long way round.

## (e) The pandas anti-join, and a genuine divergence from SQL

```python
import pandas as pd


def find_customers_isin(visits: pd.DataFrame,
                        transactions: pd.DataFrame) -> pd.DataFrame:
    transacted = visits["visit_id"].isin(transactions["visit_id"])

    result = (visits[~transacted]
              .groupby("customer_id", as_index=False)
              .size()
              .rename(columns={"size": "count_no_trans"}))

    return result
```

`~isin` is the literal transliteration of `NOT IN`, and it avoids building the merged frame at
all — it hashes `transactions["visit_id"]` and probes once per visit, which is both faster and
lighter than the merge for this particular question.

And here is the divergence worth remembering: **this version does not inherit the SQL `NOT IN`
bug.** pandas' `isin` is two-valued and treats NaN as an ordinary matchable value, so a NaN in
`transactions["visit_id"]` does not poison the result — it just fails to match any real
`visit_id`. Verified directly: with the NULL-`visit_id` row added, the SQL `NOT IN` returns
nothing while `~isin` returns the correct three rows.

The transferable point is not "pandas is better" — it is that **`NOT IN`-shaped code is safe or
unsafe depending on the logic system underneath it**, so you cannot carry the habit from one
language to the other in either direction. In SQL, prefer `NOT EXISTS`. In pandas, `~isin` is
fine, and `merge`-then-`isna` is the version that mirrors the SQL you would actually ship.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Anti-join then aggregate — `LEFT JOIN` on the key, keep the rows where the right
table's **primary key** is NULL, then `GROUP BY customer_id` with `COUNT(*)`
**Brute Force:** Correlated `(SELECT COUNT(*) FROM Transactions WHERE visit_id = v.visit_id) = 0`
per visit; in pandas, `iterrows` plus a boolean mask over the whole transactions frame
**Brute Time:** `Θ(V · T)` — and it counts every matching transaction when a single bit ("any?")
would do, so it also pays for the fan-out
**Bottleneck:** "Does any transaction reference this visit?" is answered from scratch once per
visit, over the same unchanged table, retaining nothing
**Key Insight:** "Did not make any transactions" is a negative existence test, so the operator is
an anti-join; and the fan-out is harmless because a matched visit contributes `k` rows that are
*all* non-NULL while an unmatched visit contributes exactly one NULL row — so surviving rows are
in bijection with empty-handed visits
**Optimal Algorithm:** `FROM Visits v LEFT JOIN Transactions t ON v.visit_id = t.visit_id
WHERE t.transaction_id IS NULL GROUP BY v.customer_id`, selecting `COUNT(*) AS count_no_trans`;
in pandas `merge(how="left")` → `.isna()` → `groupby(...).size()` → rename
**Optimal Time:** `O(V + T)` expected for a hash anti-join plus `O(V)` to group;
`O(V log T)` with an index on `Transactions(visit_id)`
**Optimal Space:** `Θ(T)` for the hash build side plus `Θ(V)` for the intermediate and group table
**Invariant:** After the filter, exactly one row exists per visit with no transaction and nothing
else — so `COUNT(*)` counts visits despite the join having multiplied rows elsewhere
**Main Edge Case:** A customer who transacted on every visit must be **absent**, not `0` — the
filter-before-group order gives that for free, while conditional aggregation needs a `HAVING`
**Main Coding Trap:** `COUNT(*)`, never `COUNT(t.transaction_id)` — every surviving
`transaction_id` is NULL by construction and `COUNT(expr)` skips NULLs, returning 0 for every
customer. Second trap: `NOT IN` returns **zero rows** if any `Transactions.visit_id` is NULL

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.sql` files, no
Python files, no notebooks. A search by problem title, by LeetCode slug
(`customer-who-visited-but-did-not-make-any-transactions`), by problem number (1581) and by
normalised filename found no implementation to compare against.

If code appears here later, five checks settle it, in this order: (a) is the join `LEFT` with
`Visits` on the left — an inner join here returns the exact complement of the right answer;
(b) does the `WHERE` test the *primary key* of `Transactions` (`transaction_id`) rather than a
nullable data column like `amount`; (c) is the aggregate `COUNT(*)` rather than
`COUNT(t.transaction_id)`, which returns 0 for every customer and is the most convincing-looking
wrong answer available; (d) if it uses `NOT IN`, is there a `visit_id IS NOT NULL` guard inside
the subquery, without which one NULL row empties the entire result; and (e) for a pandas version,
is `how="left"` present, is the null test `.isna()` rather than `== None`, is the aggregate
`.size()` rather than `.count()`, and is the output column renamed to exactly `count_no_trans`.
