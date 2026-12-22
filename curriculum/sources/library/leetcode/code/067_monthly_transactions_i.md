# Monthly Transactions I

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/monthly-transactions-i
**Topics:** Database, Aggregation, GROUP BY, Conditional Aggregation, Pandas
**Main Pattern:** Conditional aggregation over a single GROUP BY (filtered subtotals in one scan)
**CSV Position:** 67
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

**This is a database question, not an array question.** That changes what "brute force versus
optimal" means. There is no nested loop to unroll and no hash map to introduce. The brute force
here is *row-by-row / correlated-subquery thinking* — "for each group, go back and re-read the
table to compute this number" — and the optimal is *one grouped scan* in which every row is
read exactly once and updates every counter it belongs to. The deliverable is MySQL, plus the
LeetCode pandas variant of the same query.

We are given one table:

```text
Transactions
| Column      | Type    |
|-------------|---------|
| id          | int     |  primary key
| country     | varchar |  nullable
| state       | enum    |  'approved' or 'declined'
| amount      | int     |
| trans_date  | date    |
```

We must produce one row for every `(month, country)` combination that actually occurs in the
data, with six columns in this exact order and spelling:

| column | meaning |
| ------ | ------- |
| `month` | the calendar month of `trans_date`, formatted `YYYY-MM` |
| `country` | the country, as stored |
| `trans_count` | number of transactions in that month/country |
| `approved_count` | how many of those were `approved` |
| `trans_total_amount` | sum of `amount` over all of them |
| `approved_total_amount` | sum of `amount` over the approved ones only |

Rows may come back in any order.

The details that actually decide whether the query is right:

- **`month` is a formatted string, not a month number.** `MONTH(trans_date)` returns `12` for
  both December 2018 and December 2019 and would merge them into one row. The year has to be
  part of the grouping key, which is why the natural expression is
  `DATE_FORMAT(trans_date, '%Y-%m')`.
- **The grouping key is derived.** No column named `month` exists; it is computed per row.
- **`country` has no `NOT NULL` in the schema, and the test data exercises that.** SQL's
  `GROUP BY` treats all NULLs as belonging to a single group and emits a row with a NULL
  country — so a NULL-country group is expected output, not something to filter away. Pandas
  does the opposite by default and silently drops it.
- **Approved counts must be `0`, not NULL and not missing, for a group with no approved rows.**
  That single requirement is what rules out `WHERE state = 'approved'` and rules out an inner
  join between two aggregates.
- Only groups present in the data appear. We are not asked to invent empty months.

What makes it a *Medium*: nothing about it is algorithmically hard, but four independent SQL
semantics traps sit on top of each other — derived grouping key, NULL grouping, filtered
aggregates, and NULL-versus-zero in `SUM`. Each one produces a query that looks right and
returns wrong rows.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the output shape: one row per month-and-country, six named columns, four of which
   are aggregates.
2. Notice out loud that two of the four measures are *filtered* versions of the other two, and
   say the consequence: they must be computed with conditional aggregation in the same scan,
   not with a second query.
3. Ask the two questions that genuinely change the query: can `country` be NULL, and what
   exact format does `month` need.
4. Then write it — it is one statement.

Something you could actually say:

> "So the output is one row per month-country pair, and four aggregates: total count and total
> amount over everything in that bucket, plus count and amount restricted to approved.
> The key thing is that those approved figures come from a *subset* of the same rows, so I
> can't put `state = 'approved'` in the `WHERE` clause — that would throw away the declined
> rows I still need for the total count. Instead the filter goes *inside* the aggregate, with
> a `CASE` or a boolean sum, so one pass over the table produces all four numbers.
> Two things I want to confirm: can `country` be NULL, because `GROUP BY` will happily make
> NULL its own group and I want to know whether you expect that row; and is `month` supposed to
> be the string `2018-12`? If so I'll group by `DATE_FORMAT(trans_date, '%Y-%m')` rather than
> `MONTH()`, because `MONTH()` alone would merge December 2018 with December 2019."

---

# 3. Clarifying Questions

- **Can `country` be NULL, and should NULL be its own output row or excluded?** This is the one
  genuinely open question, and it is also the trap. The schema permits NULL and LeetCode's
  hidden tests use it.
- **Exact format of `month`:** `2018-12`, `2018-12-01`, or `12`? The grader compares strings.
- **Should months with no transactions appear at all?** For this problem no — but in a real
  reporting job you would need a calendar dimension and a `LEFT JOIN`, which is a completely
  different query.
- **Is `state` guaranteed to be exactly `'approved'` / `'declined'`, or could it be NULL or
  differently cased?** It changes whether `state = 'approved'` or `state <> 'declined'` is the
  safer predicate.
- **Can `amount` be negative** (refunds/chargebacks)? It does not change the query, but it
  changes whether `approved_total_amount <= trans_total_amount` is a valid sanity check.
- **Is any particular row ordering required?** (Stated: any order — so no `ORDER BY`.)

Do **not** ask whether you can use `GROUP BY`, or what `SUM` does.

**Which constraints actually decide the approach.** SQL problems do not hand you an `n <= 10^5`
line, so read the *shape* instead. Three facts decide everything here:

1. **Every output column is an aggregate over a partition of one table.** No join is needed, no
   subquery is needed — one `GROUP BY` is sufficient by construction.
2. **The filtered measures and the unfiltered measures come from the same rows.** That forbids
   `WHERE` and mandates conditional aggregation. If they came from *different* tables you would
   be forced into a join, and the whole discussion would change.
3. **The grouping key is a function of a column, not a column.** So no index on `trans_date`
   can serve the grouping directly — the engine must evaluate `DATE_FORMAT` per row and build
   the groups by hashing. At real scale that is the argument for a stored generated column, and
   it is worth saying out loud even though LeetCode's tables are tiny.

---

# 4. What Should I Notice?

### Every requested number is an aggregate over the same bucket

`trans_count`, `approved_count`, `trans_total_amount`, `approved_total_amount` all describe the
same set of rows: those sharing a month and a country. When every output column is an aggregate
of one partition, the answer is a single `GROUP BY` — reaching for a join or a subquery means
you have not noticed that all four numbers live in the same bucket.

### Two of the four measures are *filtered* versions of the other two

This is the actual technique of the problem. You need both "count all rows" and "count the
approved rows" from the same scan. `WHERE state = 'approved'` cannot do it, because it deletes
the rows that `trans_count` needs. The move is to push the predicate **into** the aggregate:

- `SUM(state = 'approved')` — in MySQL a comparison evaluates to `1` or `0`, so summing it
  counts the matching rows.
- `SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END)` — add `amount` for the matching
  rows, `0` for the rest.

That is the *conditional aggregation* pattern, and it generalises to any number of filtered
subtotals from a single pass.

### The grouping key must be computed, and the year is part of it

`trans_date` is a date; `month` is a presentation string. `DATE_FORMAT(trans_date, '%Y-%m')`
produces `'2018-12'`. Any formulation that drops the year (`MONTH()`, `EXTRACT(MONTH ...)`)
merges different years into one bucket — a bug that is invisible in the sample data because it
happens to span only two months.

### `country` is a nullable `varchar`, and NULL behaves differently in two places

This is the subtlest thing in the problem, and it is worth naming precisely because SQL uses
*two different* NULL comparison semantics:

- In `GROUP BY`, `ORDER BY`, `DISTINCT` and `UNION`, NULLs are treated as **not distinct** from
  each other — all NULL countries land in one group and produce one output row with a NULL
  country.
- In `WHERE`, `ON` and any `=` comparison, `NULL = NULL` is **unknown**, so a row with a NULL
  country matches nothing.

The single-`GROUP BY` solution only ever uses the first semantics, so it handles NULL correctly
with no special code. Every solution built on a join or a correlated subquery uses the second
and needs `<=>` (MySQL's NULL-safe equality) to avoid silently emitting zeros.

### "Results may be returned in any order"

No `ORDER BY`. Adding one is harmless but it is dead work, and — more importantly — it means
you must not *rely* on ordering anywhere in your reasoning.

---

# 5. Brute-Force Approach

## Intuition

Think the way a spreadsheet user thinks: first list every distinct month-and-country pair, then
for each pair go back to the table and count the rows, count the approved rows, add up the
amounts, and add up the approved amounts. Four questions per group, each answered by its own
look at the data.

In SQL that is a `SELECT DISTINCT` driver with four correlated subqueries. In pandas it is a
loop over the distinct keys with a boolean filter of the whole frame per key. They are the same
idea and they have the same cost.

## Algorithm

1. Compute the month string for every row.
2. Collect the distinct `(month, country)` pairs.
3. For each pair, re-scan the table keeping only rows with that month and country.
4. From that filtered block, count the rows and sum `amount`.
5. Filter the block again to the approved rows; count them and sum their `amount`.
6. Emit one output row per pair.

**Brute-force SQL** (the correlated-subquery version):

```sql
SELECT DISTINCT
    DATE_FORMAT(t.trans_date, '%Y-%m') AS month,
    t.country                          AS country,
    (SELECT COUNT(*) FROM Transactions x
      WHERE DATE_FORMAT(x.trans_date, '%Y-%m') = DATE_FORMAT(t.trans_date, '%Y-%m')
        AND x.country <=> t.country)                      AS trans_count,
    (SELECT COUNT(*) FROM Transactions x
      WHERE DATE_FORMAT(x.trans_date, '%Y-%m') = DATE_FORMAT(t.trans_date, '%Y-%m')
        AND x.country <=> t.country
        AND x.state = 'approved')                         AS approved_count,
    (SELECT IFNULL(SUM(x.amount), 0) FROM Transactions x
      WHERE DATE_FORMAT(x.trans_date, '%Y-%m') = DATE_FORMAT(t.trans_date, '%Y-%m')
        AND x.country <=> t.country)                      AS trans_total_amount,
    (SELECT IFNULL(SUM(x.amount), 0) FROM Transactions x
      WHERE DATE_FORMAT(x.trans_date, '%Y-%m') = DATE_FORMAT(t.trans_date, '%Y-%m')
        AND x.country <=> t.country
        AND x.state = 'approved')                         AS approved_total_amount
FROM Transactions t;
```

Note `<=>` already. Writing the obvious `x.country = t.country` there is not a style issue —
it is a wrong answer, because `NULL = NULL` is unknown, so every subquery returns `0` for the
NULL-country group while the driver still emits the row. You get a row that says a country had
zero transactions in a month where it plainly had some.

## Python Code

```python
import pandas as pd


def monthly_transactions(transactions: pd.DataFrame) -> pd.DataFrame:
    df = transactions.copy()
    df["month"] = pd.to_datetime(df["trans_date"]).dt.strftime("%Y-%m")

    output_columns = ["month", "country", "trans_count", "approved_count",
                      "trans_total_amount", "approved_total_amount"]

    rows = []
    seen = set()
    for month, country in zip(df["month"], df["country"]):
        key = (month, None if pd.isna(country) else country)
        if key in seen:
            continue
        seen.add(key)

        # One full re-scan of the table for every group - and note that a plain
        # `df["country"] == country` never matches NULL, so NULL groups need
        # their own comparison.
        if key[1] is None:
            block = df[(df["month"] == month) & (df["country"].isna())]
        else:
            block = df[(df["month"] == month) & (df["country"] == country)]

        approved = block[block["state"] == "approved"]
        rows.append({
            "month": month,
            "country": country,
            "trans_count": len(block),
            "approved_count": len(approved),
            "trans_total_amount": int(block["amount"].sum()),
            "approved_total_amount": int(approved["amount"].sum()),
        })

    return pd.DataFrame(rows, columns=output_columns)
```

## Time Complexity

Let `n` be the number of rows and `G` the number of distinct `(month, country)` groups.

The driver itself costs one pass, O(n). Then each of the `G` groups triggers four scans of the
whole table — in the pandas version, four boolean masks over `n` rows; in the SQL version, four
correlated subqueries, each of which the engine may execute once per driver row. So the work is
**Θ(G · n)** comparisons, and in the SQL version the driver is `SELECT DISTINCT` over *n* rows
rather than *G*, so an un-optimised engine can execute the subqueries `n` times, giving
**Θ(n²)**.

For LeetCode's toy tables that is invisible. For a payments table with 50 million rows and
2 000 month-country groups it is `10^11` row visits, which is the difference between a query
that finishes and one that does not.

Modern optimisers sometimes rewrite correlated subqueries into a join with an aggregate, but
you cannot count on it — and four separate subqueries over the same predicate is exactly the
shape optimisers handle worst.

## Space Complexity

**O(G)** for the result plus, in the pandas version, an O(n) boolean mask allocated and
discarded per group. Nothing here is asymptotically wasteful in memory; the cost is entirely in
repeated reads.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is easy to name: **the same partition is rebuilt four times per group, and
the whole table is re-read once per group.** Every one of those scans is re-deriving a fact the
engine could have accumulated while it was already looking at the row. A row belonging to
`('2019-01', 'US')` is read by all four `('2019-01', 'US')` subqueries, and it is also read and
rejected by the subqueries of every *other* group.

There is a second, worse problem, and it is about correctness rather than speed: the brute
force introduces a NULL-comparison bug that the single-scan version cannot have. Because the
correlation is expressed as an `=` predicate, NULL countries need the special `<=>` operator; a
correct-looking query with `=` silently reports zeros. The optimal solution never writes a
comparison between two country values at all, so the bug has nowhere to live.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three distinct repetitions, and it is worth separating them because they are removed by
different parts of the fix.

1. **The partition is rebuilt per group.** Each correlated subquery re-derives "the set of rows
   with this month and this country" from scratch. But the engine builds *all* partitions at
   once, for free, when it does a hash aggregate.
2. **The partition is rebuilt per measure.** Even within one group, the four subqueries each
   walk the same rows. `trans_count` and `trans_total_amount` want exactly the same rows;
   `approved_count` and `approved_total_amount` want the same subset of them.
3. **`DATE_FORMAT(trans_date, '%Y-%m')` is recomputed on every comparison** — once for the
   driver row and once for every candidate row inside every subquery. That is `G · n` string
   formatting operations instead of `n`.

## What information do I wish I had?

> "I wish I could look at each row exactly once, drop it into the right bucket, and have it
> update all four of that bucket's running totals as it goes — adding `1` to the transaction
> count and `amount` to the total unconditionally, and adding `1` and `amount` to the approved
> counters only when the row is approved."

Say it that way and the answer writes itself: what I have described *is* a grouped scan with
conditional aggregation. The wish for "update the approved counters only when the row is
approved" is the part that people mistranslate into `WHERE`, and getting it into the aggregate
instead is the whole step.

## What data structure or technique provides that?

**`GROUP BY` on the derived key, with the filter pushed inside the aggregate functions.**

The engine builds a hash table keyed by `(month, country)`; each row hashes to its bucket and
updates four accumulators in place. That is one pass and one pass only.

The two conditional aggregates:

- **`SUM(state = 'approved')`.** In MySQL a boolean expression is the integer `1` or `0`, so the
  sum is the count of matching rows. `COUNT(state = 'approved')` is the classic wrong version:
  `COUNT(expr)` counts rows where `expr` is **not NULL**, and `0` is not NULL, so it counts
  every row — it returns `trans_count`, silently. The portable spelling is
  `SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END)`, and the standard-SQL spelling
  (PostgreSQL, SQLite 3.30+) is `COUNT(*) FILTER (WHERE state = 'approved')`.
- **`SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END)`.** The `ELSE 0` is not
  decoration. Without it, a group where nothing was approved sums a column that is NULL in
  every row, and `SUM` over all-NULL returns **NULL**, not `0` — so an all-declined month would
  report `null` where the grader expects `0`. (`IFNULL(SUM(...), 0)` fixes it after the fact;
  `ELSE 0` prevents it.)

Why not two queries joined together? Because the approved-only aggregate is missing any group
with zero approved rows. You would need a `LEFT JOIN`, plus `IFNULL` on both approved columns,
plus a NULL-safe `<=>` on the country join key. Three extra failure modes to buy nothing — see
section 21, where that version is written out.

Why not a window function? `SUM(...) OVER (PARTITION BY ...)` computes the same numbers but
keeps one output row per *input* row, so you would then need a `DISTINCT` or a second grouping
to collapse them. Window functions are for when you need the aggregate *alongside* the detail;
here we want the detail gone.

## What complexity does that remove?

- `G` table scans collapse to **1**.
- Four scans per group collapse to **1** scan with four accumulators.
- `G · n` evaluations of `DATE_FORMAT` collapse to **n**.
- The NULL-comparison bug disappears entirely, because the query no longer compares two country
  values to each other — it only hashes each country value into a bucket, and hashing treats
  NULL as an ordinary key.

The result is **Θ(G · n) → Θ(n)** time with **Θ(G)** memory for the hash table: one sequential
read of the table, one output row per group.

---

# 7. Optimal Approach

## Core Idea

One statement. Group the table by `(DATE_FORMAT(trans_date, '%Y-%m'), country)` and compute all
four measures as aggregates over each group, pushing the `state = 'approved'` test inside the
two aggregates that need it so that a single scan produces both the totals and the approved
subtotals.

## Why This Works

`DATE_FORMAT` is a function, so every row maps to exactly one month string; paired with its
country value, every row belongs to exactly one group. The groups therefore **partition** the
table: no row is counted twice, and no row is left out. Each aggregate is then a sum over its
own partition block, which is exactly the definition of each requested output column.

The two conditional aggregates work because they are defined on *every* row of the block, not
on a filtered subset: an approved row contributes `1` and `amount`, a declined row contributes
`0` and `0`. Summing over the whole block therefore yields the approved-only figures while
still letting the same block produce the unfiltered figures.

## Invariant

**After the grouped scan, for every key `(m, c)` that occurs in the table:**

- `trans_count` = the number of rows whose month string is `m` and whose country is `c`
  (with NULL counting as equal to NULL, matching `GROUP BY` semantics);
- `trans_total_amount` = the sum of `amount` over exactly those rows;
- `approved_count` = the number of those rows with `state = 'approved'`;
- `approved_total_amount` = the sum of `amount` over exactly those rows.

And the global reconciliation invariant, which is the thing to assert in a test:
`SUM(trans_count)` over all output rows equals the table's row count, and
`SUM(trans_total_amount)` equals `SELECT SUM(amount) FROM Transactions`. If either fails, rows
were lost or double-counted — the two failure modes a grouping query can have.

---

# 8. Step-by-Step Optimal Algorithm

1. Derive the grouping key from `trans_date`: `DATE_FORMAT(trans_date, '%Y-%m')`, aliased
   `month`. Keep the year — this is not `MONTH()`.
2. Group by that expression together with `country`. Do not filter anything out first.
3. `COUNT(*)` gives `trans_count`. Use `*`, not a column name, so that NULLs in any column
   cannot reduce the count.
4. `SUM(amount)` gives `trans_total_amount`.
5. `SUM(state = 'approved')` gives `approved_count` — the boolean is 1/0 per row. (Portably:
   `SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END)`.)
6. `SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END)` gives `approved_total_amount`.
   The `ELSE 0` guarantees a zero rather than a NULL for all-declined groups.
7. Alias all six columns with exactly the names the problem asks for, in the order it asks for.
8. No `ORDER BY`, no `HAVING`, no join, no subquery.

For the pandas version the same seven steps become: format the month, add an `is_approved` 0/1
column, add an `approved_amount = amount * is_approved` column, `groupby(["month", "country"],
dropna=False)`, named-aggregate the four measures, and `reset_index()` so the keys come back as
columns rather than an index.

---

# 9. Optimal Python Solution

**MySQL — the primary deliverable:**

```sql
SELECT
    DATE_FORMAT(trans_date, '%Y-%m')                          AS month,
    country                                                   AS country,
    COUNT(*)                                                  AS trans_count,
    SUM(state = 'approved')                                   AS approved_count,
    SUM(amount)                                               AS trans_total_amount,
    SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END)  AS approved_total_amount
FROM Transactions
GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country;
```

MySQL also permits `GROUP BY month, country` using the select-list alias, which is shorter and
commonly seen — but repeating the expression is portable to engines that reject alias
references in `GROUP BY`, and it is never wrong.

**Pandas — the LeetCode Python 3 variant:**

```python
import pandas as pd


def monthly_transactions(transactions: pd.DataFrame) -> pd.DataFrame:
    df = transactions.copy()

    df["month"] = pd.to_datetime(df["trans_date"]).dt.strftime("%Y-%m")
    df["is_approved"] = (df["state"] == "approved").astype(int)
    df["approved_amount"] = df["amount"] * df["is_approved"]

    # dropna=False keeps rows whose country is NULL as their own group, which is
    # what SQL's GROUP BY does.
    return (
        df.groupby(["month", "country"], dropna=False)
          .agg(
              trans_count=("id", "count"),
              approved_count=("is_approved", "sum"),
              trans_total_amount=("amount", "sum"),
              approved_total_amount=("approved_amount", "sum"),
          )
          .reset_index()
    )
```

Three lines carry the whole translation. `is_approved` as a 0/1 integer is pandas' equivalent
of `SUM(state = 'approved')`. `approved_amount = amount * is_approved` is the equivalent of
`CASE WHEN ... THEN amount ELSE 0 END` — multiplying by zero *is* the `ELSE 0`, which is why
an all-declined group sums to `0` rather than `NaN`. And `dropna=False` is the equivalent of
SQL grouping NULLs together instead of discarding them.

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n)** row visits, where `n` is the number of rows in `Transactions`. The engine reads each
row once; for each row it evaluates `DATE_FORMAT` once, hashes the `(month, country)` pair once,
and performs four constant-time accumulator updates. Producing the result set is then Θ(G)
where `G` is the number of distinct groups, and `G <= n`. So total work is Θ(n + G) = **Θ(n)**.

Two honest qualifications:

- That assumes a **hash aggregate**. An engine that implements `GROUP BY` by sorting pays
  Θ(n log n) instead. MySQL 8 uses a hash aggregate for this shape when the grouping set fits
  in memory and spills to a temporary table otherwise.
- Because the grouping key is an **expression**, no ordinary index on `trans_date` helps — the
  engine cannot seek to `'2019-01'`. It must evaluate the function per row. A stored generated
  column `trans_month` with an index on `(trans_month, country)` turns the aggregation into an
  ordered index scan and removes the per-row formatting; that is the production answer and a
  good thing to volunteer.

The pandas version is Θ(n) for the same reason: `groupby` factorises the keys with a hash pass
and then aggregates with vectorised reductions, all linear in the number of rows.

## Space Complexity

**Θ(G)** — one hash-table entry per distinct `(month, country)` pair, each holding four
accumulators, which is also the size of the result. `G` is bounded by the number of months
times the number of countries, and in practice by `n`. Nothing scales with the size of any
individual group, because the aggregates are running totals rather than materialised blocks.

The pandas version additionally allocates three helper columns of length `n` (`month`,
`is_approved`, `approved_amount`), so it is Θ(n + G) in memory. You could avoid them by
aggregating with lambdas, but that costs a Python-level call per group and is slower; the
helper columns are the right trade in pandas.

---

# 11. Why Is This Optimal?

**Time: yes, up to constants, with a real argument.** Every row of the table affects some
output number — its `amount` is inside exactly one `trans_total_amount`. So any correct query
must read every row: if it skipped one, an adversary could change that row's `amount` and the
answer would change without the query noticing. That gives an **Ω(n) lower bound**, and the
grouped scan is Θ(n). It is also Ω(G) simply to write the output, and we are Θ(G) there too.

**Space:** Θ(G) is the size of the result, so no algorithm can use less while materialising the
answer. A streaming consumer could emit groups incrementally if the input were sorted by the
grouping key, reducing peak memory to one group at a time — that is exactly what a sort-based
aggregate does, trading Θ(n log n) time for Θ(1) working memory.

**What "optimal" additionally means in a database context**, which is worth saying because it
is not the same as the array-problem sense: the query plan matters as much as the asymptotics.
The same Θ(n) query can run ten times faster with a covering index on the generated month
column (an index-only scan avoids touching the heap), and a pre-aggregated monthly rollup table
refreshed incrementally turns the report into an Θ(G) lookup. Those are constant-factor and
architectural wins, not complexity wins, but they are what an interviewer means by "how would
you make this fast on a billion rows".

---

# 12. Correctness Reasoning

**The groups partition the table.** `DATE_FORMAT(trans_date, '%Y-%m')` is a total function of
`trans_date`, so every row yields exactly one month string. Pairing it with the row's `country`
gives exactly one key per row. `GROUP BY` places each row into the bucket of its key, and its
comparison semantics treat two NULL countries as belonging to the same group (this is the
"not distinct" comparison, the same one `DISTINCT` and `UNION` use — deliberately different
from `=` in a `WHERE` clause). Therefore the buckets are disjoint and their union is the whole
table: no row is counted twice, none is dropped.

**`trans_count` is right.** `COUNT(*)` counts rows in the bucket regardless of NULLs in any
column. `COUNT(country)` would *not* be right — it skips NULL countries, which in the
NULL-country group means it would report `0` for a group that plainly has rows.

**`trans_total_amount` is right.** `SUM(amount)` adds every row's `amount` in the bucket.
`amount` is `int` and non-nullable in this schema, so no NULL-skipping subtlety arises; if it
were nullable, `SUM` would ignore NULLs, which is usually what you want but should be stated.

**`approved_count` is right.** For each row, `state = 'approved'` evaluates to `1` when the
state is approved and `0` otherwise, so summing over the bucket counts exactly the approved
rows. If `state` could be NULL, the expression would be NULL for those rows and `SUM` would
skip them — still the right count, since a NULL state is not `'approved'`. Contrast
`COUNT(state = 'approved')`, which counts every row for which the expression is *non-NULL*, and
`0` is non-NULL: it returns `trans_count`, not the approved count.

**`approved_total_amount` is right, including the zero case.** The `CASE` maps approved rows to
their `amount` and every other row to `0`, so the bucket's sum is the approved amount. The
`ELSE 0` is load-bearing: with `CASE WHEN state = 'approved' THEN amount END` and no `ELSE`,
non-approved rows yield NULL, and a bucket in which *nothing* was approved sums an all-NULL
column — `SUM` over all NULLs returns **NULL**, not `0`. The expected output for an all-declined
month is `0`.

**Each group appears exactly once.** `GROUP BY` emits one row per distinct key, so there are no
duplicate `(month, country)` rows and no invented combinations — a country that transacted in
January but not February produces a January row and no February row, which is what the problem
asks for. (Contrast a cross join with a calendar table, which would invent the missing rows.)

**Ordering is irrelevant.** The problem accepts any order, and the query specifies none.

**The pandas version mirrors each step.** `dropna=False` reproduces `GROUP BY`'s NULL-grouping;
`("id", "count")` reproduces `COUNT(*)` because `id` is the primary key and therefore never
NULL; `is_approved` summed reproduces `SUM(state = 'approved')`; and `amount * is_approved`
reproduces the `CASE ... ELSE 0`, giving integer `0` — never `NaN` — for an all-declined group.
`reset_index()` turns the two grouping levels back into ordinary columns, which the LeetCode
checker requires.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Group with **no approved** transactions | Two `declined` US rows in `2019-03` | `WHERE state='approved'` drops the group entirely; `CASE` without `ELSE 0` reports `NULL` | `SUM(state='approved')` → `0`; `ELSE 0` forces `approved_total_amount` → `0` |
| **NULL country** | Two rows with `country = NULL` in `2019-05` | pandas `groupby` silently deletes the group; a join or correlated subquery on `=` reports zeros | `GROUP BY` puts all NULLs in one bucket; pandas `dropna=False` does the same |
| Same month, **different years** | `2018-06` and `2019-06` | `MONTH(trans_date)` merges them into one row | `DATE_FORMAT(..., '%Y-%m')` keeps the year in the key |
| **Month boundary** | `2018-12-31` and `2019-01-01` | Off-by-one date bucketing, or grouping by week/quarter by accident | Two distinct month strings → two rows |
| **Single row** table | one approved CA row | Aggregation code that assumes more than one row per group | One bucket, `trans_count = approved_count = 1` |
| **Empty** table | no rows | `SELECT` returning one all-NULL row (what a bare aggregate with no `GROUP BY` does); pandas raising on `.dt` of an empty object column | `GROUP BY` with no rows returns zero rows; `pd.to_datetime` on an empty column is fine and the result keeps its six columns |
| Country present in one month but **not another** | `DE` in January only | A cross join with a calendar/country list invents a February `DE` row of zeros | Only keys that occur in the data become groups |
| `amount = 0` rows | two zero-amount `IN` rows | Treating `SUM(amount) = 0` as "no rows" and dropping the group | The group exists because rows exist; the sums are legitimately `0` |

---

# 14. Dry Run the Optimal Solution

The official example:

```text
| id  | country | state    | amount | trans_date |
| 121 | US      | approved | 1000   | 2018-12-18 |
| 122 | US      | declined | 2000   | 2018-12-19 |
| 123 | US      | approved | 2000   | 2019-01-01 |
| 124 | DE      | approved | 2000   | 2019-01-07 |
```

Walking the single scan, one row at a time, showing each bucket after the update
(`tc` = trans_count, `ac` = approved_count, `tt` = trans_total_amount, `at` = approved_total):

| row | key built | `state='approved'` | `CASE ... amount` | bucket after update |
| --- | --------- | ------------------ | ----------------- | ------------------- |
| 121 | `('2018-12','US')` | 1 | 1000 | `('2018-12','US')` → tc 1, ac 1, tt 1000, at 1000 |
| 122 | `('2018-12','US')` | 0 | 0 | `('2018-12','US')` → tc 2, ac 1, tt 3000, at 1000 |
| 123 | `('2019-01','US')` | 1 | 2000 | `('2019-01','US')` → tc 1, ac 1, tt 2000, at 2000 |
| 124 | `('2019-01','DE')` | 1 | 2000 | `('2019-01','DE')` → tc 1, ac 1, tt 2000, at 2000 |

Emitting the three buckets:

```text
| month   | country | trans_count | approved_count | trans_total_amount | approved_total_amount |
| 2018-12 | US      | 2           | 1              | 3000               | 1000                  |
| 2019-01 | US      | 1           | 1              | 2000               | 2000                  |
| 2019-01 | DE      | 1           | 1              | 2000               | 2000                  |
```

The interesting row is **122**: it is declined, so it adds `1` to `tc` and `2000` to `tt` while
adding `0` to both approved accumulators. A `WHERE state = 'approved'` query never sees this
row at all and would report `trans_count = 1, trans_total_amount = 1000` for December — the
single most common wrong answer to this problem.

---

# 15. How I Would Explain This While Coding

> "The output is one row per month-country bucket, so this is a `GROUP BY`. The grouping key
> isn't a column though — `month` has to be derived from `trans_date`, and it needs the year in
> it, so `DATE_FORMAT(trans_date, '%Y-%m')`. If I used `MONTH()` I'd merge December 2018 with
> December 2019.
> Now the four measures. `COUNT(*)` and `SUM(amount)` are straightforward. The approved ones
> are the interesting part: they're a filtered subset of the *same* rows, so I can't filter in
> the `WHERE` clause — that would delete the declined rows I still need for the totals. I push
> the condition into the aggregate instead. `SUM(state = 'approved')` counts them, because a
> comparison is 1 or 0 in MySQL. And `SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END)`
> gives the approved amount — the `ELSE 0` matters, because without it a month where nothing
> was approved sums a column of NULLs and returns NULL instead of 0.
> One more thing: `country` is nullable, and `GROUP BY` treats all the NULLs as one group and
> emits a NULL country row. That's the behaviour I want, and it's a reason to prefer this over
> a join — a join on `country = country` would drop the NULL group, and I'd need `<=>` to fix
> it.
> No `ORDER BY`, since any order is accepted. One scan of the table, one hash bucket per
> month-country pair."

---

# 16. How I Should Code It in an Interview

1. Write the `SELECT` list first, in the exact column order the problem gives, and alias every
   column immediately. The grader compares names.
2. Write `DATE_FORMAT(trans_date, '%Y-%m') AS month` — say "with the year" as you type it.
3. Write `COUNT(*)` and `SUM(amount)` — the two unconditional aggregates.
4. Write the two conditional aggregates, and say why the condition is inside and not in `WHERE`.
5. `FROM Transactions`, then `GROUP BY` repeating the `DATE_FORMAT` expression and `country`.
6. Stop. No `ORDER BY`, no `HAVING`, no subquery.

Order-of-operations traps that actually bite here:

> **The filter goes inside the aggregate, never in `WHERE`.** `WHERE` runs *before* grouping, so
> `WHERE state = 'approved'` removes declined rows from the buckets entirely and corrupts
> `trans_count` and `trans_total_amount`. Remember the pipeline order: `FROM → WHERE → GROUP BY
> → aggregates → HAVING → SELECT aliases → ORDER BY`. Anything you want counted must survive
> `WHERE`.

> **`SUM(<predicate>)`, not `COUNT(<predicate>)`.** `COUNT` counts non-NULL values, and `0` is
> non-NULL, so `COUNT(state = 'approved')` returns the total row count. This one is quiet — it
> produces plausible numbers that happen to equal `trans_count`.

> **`ELSE 0` in the amount `CASE`.** Skip it and all-declined groups come back `NULL` instead
> of `0`. If you would rather write `SUM(IF(state='approved', amount, 0))`, that is the same
> thing; just do not leave the else-branch off.

> **`GROUP BY` the expression, not the raw date and not just the country.** Grouping by
> `trans_date` gives one row per *day*; grouping by `country` alone merges every month;
> grouping by `id` (the primary key) gives one row per transaction, which looks superficially
> plausible in the sample data because most keys are unique.

> **Do not select an ungrouped column.** With `ONLY_FULL_GROUP_BY` disabled, MySQL will happily
> return an arbitrary `id` or `amount` alongside your aggregates instead of erroring. That is a
> silent wrong answer, and it is why every non-aggregated column in the `SELECT` list must also
> be in the `GROUP BY`.

In the pandas version the equivalent traps are:

> **`dropna=False`.** Without it, `groupby` deletes every row whose grouping key is NaN — the
> NULL-country group vanishes and the row counts no longer reconcile with the table.

> **`reset_index()`.** Without it the two grouping keys stay in a `MultiIndex` and the returned
> frame has only four columns, which the checker rejects.

> **Named aggregation** (`trans_count=("id", "count")`) rather than `.agg({...})` followed by a
> rename — it gets the names and the column order right in one step, and column order is part
> of the expected answer.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
Input:
| id  | country | state    | amount | trans_date |
| 121 | US      | approved | 1000   | 2018-12-18 |
| 122 | US      | declined | 2000   | 2018-12-19 |
| 123 | US      | approved | 2000   | 2019-01-01 |
| 124 | DE      | approved | 2000   | 2019-01-07 |

Expected: 3 rows
('2018-12','US',2,1,3000,1000), ('2019-01','US',1,1,2000,2000), ('2019-01','DE',1,1,2000,2000)

The official example. Catches `WHERE state='approved'` (December would show trans_count 1 and
trans_total_amount 1000) and catches grouping by country alone (the two US months would merge).
```

```text
Input:
| 1 | US | declined | 500 | 2019-03-04 |
| 2 | US | declined | 700 | 2019-03-30 |

Expected: ('2019-03','US',2,0,1200,0)

A group with zero approved transactions. Catches a missing `ELSE 0` (approved_total_amount
comes back NULL) and catches any solution built on an INNER JOIN between two aggregates, which
loses the group entirely.
```

```text
Input:
| 1 | NULL | approved | 100 | 2019-05-01 |
| 2 | NULL | declined | 200 | 2019-05-02 |
| 3 | US   | approved | 300 | 2019-05-03 |

Expected: 2 rows -> ('2019-05', NULL, 2, 1, 300, 100) and ('2019-05','US',1,1,300,300)

NULL country. Catches pandas `groupby` without dropna=False (the NULL row disappears), and
catches any correlated subquery or join using `=` on country instead of `<=>` (the NULL group
reports zeros).
```

```text
Input:
| 1 | US | approved | 10 | 2018-06-15 |
| 2 | US | declined | 20 | 2019-06-15 |

Expected: ('2018-06','US',1,1,10,10) and ('2019-06','US',1,0,20,0)

Same month number, different years. Catches MONTH(trans_date) or any format string without %Y,
which merges these into one row of trans_count 2.
```

```text
Input:
| 1 | US | approved | 10 | 2018-12-31 |
| 2 | US | approved | 20 | 2019-01-01 |

Expected: ('2018-12','US',1,1,10,10) and ('2019-01','US',1,1,20,20)

Month boundary one day apart. Catches date-truncation errors and any accidental grouping by
week or quarter.
```

```text
Input: empty table

Expected: zero rows, six columns

Catches a bare aggregate with no GROUP BY (which returns one all-NULL row), and catches a
pandas version that raises on `.dt` accessor over an empty object-dtype column.
```

---

# 18. Common Interview Mistakes

- **`WHERE state = 'approved'`.** The defining mistake of this problem. `WHERE` runs before
  grouping, so it destroys `trans_count` and `trans_total_amount`. The filter belongs inside
  the aggregates.
- **`COUNT(state = 'approved')` instead of `SUM(state = 'approved')`.** Counts every row,
  because `COUNT(expr)` counts non-NULLs and `0` is not NULL.
- **`MONTH(trans_date)` or `DATE_FORMAT(trans_date, '%m')`.** Merges the same month across
  years. Always keep `%Y`.
- **`DATE_FORMAT(trans_date, '%Y-%m-%d')` or `LEFT(trans_date, 7)`.** The first groups by day;
  the second happens to work on a `DATE` in MySQL because of implicit string conversion, but it
  breaks silently the day the column becomes a `DATETIME` or the session's date format changes.
  Use the explicit format function.
- **Omitting `ELSE 0`** in the amount `CASE`, so all-declined groups return NULL instead of 0.
- **Two aggregate subqueries joined with `INNER JOIN`.** Groups with no approved transactions
  vanish from the result. It has to be a `LEFT JOIN` with `IFNULL`, at which point the
  conditional aggregate is strictly simpler.
- **Joining on `a.country = b.country` when country is nullable.** NULL groups silently drop
  out (or report zeros). MySQL's NULL-safe operator is `<=>`; PostgreSQL spells it
  `IS NOT DISTINCT FROM`.
- **Filtering out NULL countries "to be safe"** with `WHERE country IS NOT NULL`. That deletes
  legitimate output rows.
- **Selecting a column that is neither grouped nor aggregated.** MySQL with
  `ONLY_FULL_GROUP_BY` off returns an arbitrary value instead of an error.
- **Adding `ORDER BY`** and treating it as required, or worse, assuming the grader depends on
  it. Any order is accepted.
- **pandas: forgetting `dropna=False`** (drops the NULL-country group) or **forgetting
  `reset_index()`** (returns four columns plus a MultiIndex).
- **pandas: `transactions["trans_date"].dt.month`** — same bug as `MONTH()`, and it returns an
  integer rather than the `YYYY-MM` string.
- **Mutating the input frame** instead of `transactions.copy()`. Harmless on LeetCode, a real
  bug in a pipeline where the caller still needs the original.

---

# 19. Pattern Recognition

## Main Pattern

**Conditional aggregation over a single `GROUP BY`** — also called filtered aggregates, or
"pivoting with `CASE`". One scan, one bucket per key, and the row-level predicates live inside
the aggregate functions so that filtered and unfiltered measures come out together.

## What clues should make me think of it?

- The output asks for **both a total and a subtotal of the same rows** — "how many, and how many
  of those were X". That phrasing is the signature.
- The requested columns look like a small **pivot**: a fixed set of categories (approved /
  declined, success / failure, per-status counts) turned into columns rather than rows.
- Every output column is an aggregate of the same partition, and there is only one table.
- A `WHERE` clause that would give you one column would destroy another.

## When should I NOT use this pattern?

- When the filtered measure needs rows the base scan **does not contain** — e.g. amounts that
  live in a separate `Chargebacks` table. Then you genuinely need a join or a `UNION ALL` of
  the two sources before aggregating.
- When you need the aggregate **alongside the detail rows** (running totals, per-row share of a
  monthly total). That is a window function: `SUM(...) OVER (PARTITION BY ...)`.
- When the categories are **dynamic** — one column per country, discovered at runtime. `CASE`
  requires you to name each column, so a dynamic pivot needs generated SQL or a client-side
  reshape (`pivot_table` in pandas).
- When the aggregation joins to another table with a **one-to-many** relationship: aggregate
  before joining, or the fan-out double-counts your sums. That bug looks exactly like a
  correct query.

## Related pattern

**Window functions** are the same computation with a different output cardinality: `GROUP BY`
collapses rows, `OVER (PARTITION BY ...)` keeps them. If the follow-up asks for "each
transaction with its month's total alongside", you switch, not patch.
**Standard-SQL `FILTER`** — `COUNT(*) FILTER (WHERE state = 'approved')` — is the same idea with
first-class syntax in PostgreSQL and SQLite; MySQL lacks it, which is why the `SUM(CASE ...)`
spelling is the one to have in your fingers.

---

# 20. Interview Follow-Ups

**"Include months where a country had no transactions at all."**
Now you need rows that do not exist in the data, so aggregation alone cannot produce them.
Build the frame first — `CROSS JOIN` a calendar of months with the distinct list of countries —
then `LEFT JOIN` the aggregate onto it and `IFNULL` every measure to `0`. This is exactly the
case where a join is genuinely required rather than an over-complication.

**"Add the approval rate as a percentage."**
`ROUND(100 * SUM(state = 'approved') / COUNT(*), 2) AS approved_pct`. Two things to say: the
denominator can never be zero because a group only exists if it has at least one row, so no
divide-by-zero guard is needed; and in engines with integer division you must multiply by
`100.0` (or cast) before dividing, or every rate comes out `0`.

**"What about *Monthly Transactions II*, with chargebacks?"**
That variant adds a `Chargebacks` table keyed by transaction id. The clean solution is to
`UNION ALL` the two sources into a single row-stream tagged with a synthetic state
(`'approved'`, `'declined'`, `'chargeback'`) and then run exactly this conditional aggregation
over the union. Trying to do it with three correlated subqueries is where people get lost.

**"How would you make this fast on 500 million rows?"**
Three levers, in order of payoff: (1) a stored generated column `trans_month AS
(DATE_FORMAT(trans_date, '%Y-%m'))` with an index on `(trans_month, country)`, so the grouping
key is stored rather than computed and the scan can be index-only; (2) partition the table by
month, so a report for one month reads one partition; (3) an incrementally-maintained rollup
table — the report becomes a point lookup, and the aggregation cost moves to write time. Also
mention that `SELECT` on a wide table benefits from a covering index that includes `state` and
`amount`, so the query never touches the heap.

**"What if `trans_date` were a `DATETIME` with a timezone?"**
`DATE_FORMAT` uses the session time zone, so the same instant can land in different months for
different sessions. Either store UTC and convert explicitly with `CONVERT_TZ`, or store the
reporting-local date alongside. This is a real production bug at month boundaries.

**"What if a third state, `'pending'`, is added?"**
`SUM(state = 'approved')` keeps working unchanged. A query written as `SUM(state <> 'declined')`
would silently start counting pending transactions as approved — a good argument for stating
predicates positively.

**"Write it in PostgreSQL / SQLite."**
PostgreSQL: `to_char(trans_date, 'YYYY-MM')` and `COUNT(*) FILTER (WHERE state = 'approved')`,
with `IS NOT DISTINCT FROM` for NULL-safe joins. SQLite: `strftime('%Y-%m', trans_date)`, and
`IS` for NULL-safe comparison. The grouping and conditional-aggregation structure is identical
in all three — only the date function and the boolean spelling move.

---

# 21. Alternative Optimal Approach

**Two grouped scans stitched together with a `LEFT JOIN`.**

```sql
SELECT
    totals.month,
    totals.country,
    totals.trans_count,
    IFNULL(approved.approved_count, 0)        AS approved_count,
    totals.trans_total_amount,
    IFNULL(approved.approved_total_amount, 0) AS approved_total_amount
FROM (
    SELECT DATE_FORMAT(trans_date, '%Y-%m') AS month,
           country                          AS country,
           COUNT(*)                         AS trans_count,
           SUM(amount)                      AS trans_total_amount
    FROM Transactions
    GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country
) AS totals
LEFT JOIN (
    SELECT DATE_FORMAT(trans_date, '%Y-%m') AS month,
           country                          AS country,
           COUNT(*)                         AS approved_count,
           SUM(amount)                      AS approved_total_amount
    FROM Transactions
    WHERE state = 'approved'
    GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country
) AS approved
  ON totals.month = approved.month
 AND totals.country <=> approved.country;
```

- Time: **Θ(n)** still, but two full scans of `Transactions` plus a join of the two aggregate
  results — roughly twice the I/O of the single-scan version for the same answer.
- Space: Θ(G) twice over, plus the join's hash table.

Three things must be right that the conditional-aggregation version does not even have to think
about: the join must be a `LEFT JOIN` (an inner join silently deletes all-declined groups); both
approved columns need `IFNULL(..., 0)` (they arrive NULL for unmatched groups); and the country
join predicate needs `<=>`, because a plain `=` never matches NULL to NULL and the NULL-country
group would come back with zeros.

Worth learning anyway, because this *is* the correct shape when the two measures come from
different tables — which is exactly the *Monthly Transactions II* follow-up. The lesson to carry
away is the rule of thumb: **same rows → conditional aggregation; different sources → join or
union, then aggregate.**

In pandas the corresponding alternative is a pivot rather than a join —
`df.pivot_table(index=["month", "country"], columns="state", values="amount",
aggfunc=["count", "sum"], fill_value=0, dropna=False)` — which gives per-state columns and then
needs flattening and renaming. It is more machinery for the same result, and the column names
end up as a `MultiIndex` you have to unpick, so the `groupby` + named-aggregation version is the
better answer here.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Conditional aggregation over a single `GROUP BY` on a derived key
**Brute Force:** `SELECT DISTINCT` driver with four correlated subqueries — or, in pandas, one
full re-scan of the frame per group
**Brute Time:** Θ(G · n), up to Θ(n²) when the engine re-runs the subqueries per driver row
**Bottleneck:** The same partition is rebuilt once per group *and* once per measure, and
`DATE_FORMAT` is recomputed on every comparison
**Key Insight:** All four measures come from the same rows, so push the `state = 'approved'`
test **inside** the aggregate (`SUM(state='approved')`,
`SUM(CASE WHEN state='approved' THEN amount ELSE 0 END)`) and let one scan fill all four
accumulators
**Optimal Algorithm:** `GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country` with `COUNT(*)`,
`SUM(amount)` and the two conditional sums; pandas: `groupby([...], dropna=False).agg(...)
.reset_index()`
**Optimal Time:** Θ(n) — one hash-aggregate pass over the table
**Optimal Space:** Θ(G) — one bucket per month-country pair
**Invariant:** The groups partition the table, so `SUM(trans_count)` equals the row count and
`SUM(trans_total_amount)` equals `SUM(amount)` over the whole table
**Main Edge Case:** A month/country with **zero approved** rows must report `0`/`0`, and a
**NULL country** must still be its own output row
**Main Coding Trap:** Never put `state = 'approved'` in `WHERE` — it runs before grouping and
destroys `trans_count`; and never drop the `ELSE 0`, or all-declined groups return `NULL`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.sql`
files, no `.py` files, no notebooks. Searching by title, by the LeetCode slug
(`monthly-transactions-i`), by the normalised filename (`067_monthly_transactions_i`) and by
the function name `monthly_transactions` found nothing to compare against.

If a solution appears here later, the five things to check are: (a) is `state = 'approved'` in
the `WHERE` clause rather than inside the aggregates, which corrupts `trans_count` and
`trans_total_amount`; (b) does the month expression include `%Y`, or does it merge the same
month across years; (c) does the amount `CASE` have an `ELSE 0`, or does an all-declined group
return `NULL`; (d) if it uses a join or a subquery, is the country comparison NULL-safe
(`<=>`), and is the join a `LEFT JOIN` with `IFNULL`; and (e) in a pandas version, are
`dropna=False` and `reset_index()` both present, and do the six output columns carry exactly the
required names in the required order.
