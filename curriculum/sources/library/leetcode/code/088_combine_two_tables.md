# Combine Two Tables

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/combine-two-tables
**Topics:** Database, SQL, Joins, Outer Join, Pandas
**Main Pattern:** LEFT (OUTER) JOIN — preserve every row of the driving table and pad the misses with NULL
**CSV Position:** 88
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

**This is a database question, not an array question.** That changes what "brute force versus
optimal" means: there is no nested loop to unroll into a hash map. The brute force here is
*row-by-row / correlated-subquery thinking* — "for each person, go back and search the address
table" — and the optimal is *one join*, in which each table is read once and the matching is
done by the engine. The deliverable is MySQL, plus the LeetCode pandas variant of the same
query.

We are given two tables:

```text
Person                              Address
| Column    | Type    |             | Column    | Type    |
|-----------|---------|             |-----------|---------|
| personId  | int     | PK          | addressId | int     | PK
| lastName  | varchar |             | personId  | int     |
| firstName | varchar |             | city      | varchar |
                                    | state     | varchar |
```

We must return four columns — `firstName`, `lastName`, `city`, `state` — with **one row for
every person**. If a person has no matching row in `Address`, the row still appears, with
`city` and `state` as NULL. Any row order is accepted.

The details that actually decide whether the query is right:

- **Every person appears, matched or not.** That sentence is the entire problem. It is not an
  edge case bolted onto a lookup; it is the definition of an *outer* join, and it is what makes
  the obvious `INNER JOIN` wrong.
- **The relationship is one-sided.** Nothing says an address without a person must appear. In
  the official example, the address row for `personId = 3` is simply discarded — there is no
  person 3. So this is a LEFT JOIN *from Person*, not a FULL OUTER JOIN.
- **`personId` is the primary key of `Person` but only an ordinary column in `Address`.** So
  `Person` has at most one row per `personId` and `Address`, in principle, may have several.
  With LeetCode's data it never does, but the two solutions in this file behave *differently*
  when it does, and knowing which behaviour you want is the interesting part.
- **The output column order is not either table's column order.** `Person` stores `lastName`
  before `firstName`; the answer wants `firstName` first. The example data makes the
  consequences of getting this backwards very visible: person 2 is
  `lastName = 'Alice'`, `firstName = 'Bob'`, so a swapped select list produces a plausible-looking
  and completely wrong row.
- **No aggregation anywhere.** Every output column is a base column copied through. No
  `GROUP BY`, no `COUNT`, no window function.

What makes it Easy: one join, four columns, no arithmetic. What makes it worth writing up: the
`INNER JOIN` version passes the eye test, produces sensible-looking output, and is wrong — and
the pandas library's *default* join type is the wrong one.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the output shape: four columns, one row per person, from two tables joined on
   `personId`.
2. Say the row-preservation requirement out loud and immediately name the operator it implies —
   that is the whole answer, and saying it early shows you read the statement rather than
   pattern-matched on "two tables".
3. Ask the one question that changes the row count: can a person have more than one address.
4. Write it — it is one statement.

Something you could actually say:

> "So I need every person in the output, whether or not they have an address, with `city` and
> `state` coming back NULL for the ones that don't. That 'whether or not' is doing all the work
> — an inner join would silently drop those people, so this has to be a `LEFT JOIN` with
> `Person` on the left, meaning `Person` is the side whose rows are preserved.
> It's one-directional: an `Address` row whose `personId` doesn't exist in `Person` just
> disappears, and that's fine — I'm not being asked for a full outer join.
> One thing I want to confirm: `addressId` is the primary key of `Address`, not `personId`, so
> in principle one person could have two address rows. If that's possible, a `LEFT JOIN` gives
> me two output rows for that person — is that what you want, or should I pick one? For this
> problem I'll assume at most one address per person, but it's worth flagging because the
> alternative solutions handle it differently.
> And I'll be careful to select `firstName` before `lastName` — the sample data has someone
> whose last name is 'Alice' and first name is 'Bob', which looks designed to catch exactly
> that."

---

# 3. Clarifying Questions

- **Can one person have several rows in `Address`?** `addressId` is the primary key, not
  `personId`, so the schema permits it. This is the only question that changes the *number* of
  output rows, and it is the one that separates the join from the subquery rewrite.
- **Should an `Address` row with no matching person appear anywhere?** No, per the example —
  but asking makes explicit that you know LEFT and FULL OUTER are different operators.
- **Can `Address.personId` itself be NULL?** Not marked `NOT NULL` in the schema. It never
  matches anything under `=`, so a LEFT JOIN is unaffected — but it silently breaks a
  `NOT IN` rewrite (see section 21), which is a real production bug and worth knowing about.
- **Can `firstName` / `lastName` be NULL?** Doesn't change the query, but it changes whether
  "NULL city" is distinguishable from "NULL because unmatched" in your own testing.
- **Is a specific row order required?** Stated: any order, so no `ORDER BY`. Adding one costs a
  sort for no benefit.
- **Should NULL be rendered as an empty string?** No — the grader wants an actual null. Do not
  reach for `IFNULL(city, '')`.

Do **not** ask what a join is, or whether you may use one.

**Which constraints actually decide the approach.** SQL problems do not hand you an
`n <= 10^5` line, so read the *shape* of the requirement instead. Three facts settle everything:

1. **The output has exactly one row per `Person` row (assuming at most one address each).**
   That fixes `Person` as the *preserved* side, which fixes the join direction. If the
   requirement had been "every address, with the person's name where known", the same data would
   demand `Address LEFT JOIN Person` — the same two tables, the opposite query.
2. **"Return null when there is no match" is the literal definition of an outer join.**
   Once you see that sentence, the operator is chosen; everything else is typing. There is no
   aggregation and no filtering, so nothing else can influence the plan.
3. **`Address.personId` is neither unique nor `NOT NULL`.** That is what makes the
   scalar-subquery and `NOT IN` rewrites *unsafe in general* even though they pass here. At real
   scale it is also what determines whether the engine can use a unique-index lookup or must
   build a hash table.

---

# 4. What Should I Notice?

### "When a person has no corresponding address record, return null"

This is not a hint, it is the specification of the operator. Relational algebra has exactly one
thing that preserves unmatched rows and pads the missing columns with NULL, and it is the outer
join. The moment that sentence appears, the query is decided; the rest of the problem is
choosing which side to preserve.

### The preservation is one-sided

Every person appears; not every address does. That rules out `FULL OUTER JOIN` (which MySQL
does not have anyway) and rules out `RIGHT JOIN` unless you also swap the table order. The
asymmetry is visible in the sample data: the address for `personId = 3` is dropped without
comment, and nobody complains.

### The join key is a primary key on one side only

`Person.personId` is unique; `Address.personId` is not declared unique. That single fact decides
three separate things: whether the join can produce more rows than `Person` has (it can, in
general), whether a scalar subquery is a legal rewrite (it is not, in general), and whether the
engine can use a unique-index lookup or must hash.

### Every output column is a base column

No `COUNT`, no `SUM`, no `DISTINCT`. That is a strong signal that the answer is a single
`SELECT` over a join with no `GROUP BY` — and it means that if your query needs a `GROUP BY`,
you have taken a wrong turn.

### The select list reorders the columns

`Person` stores `lastName` then `firstName`; the answer wants the opposite. `SELECT *` is
therefore wrong regardless of the join, and the sample data (`lastName = 'Alice'`,
`firstName = 'Bob'`) is chosen so a swap looks superficially fine.

### In pandas, the default is the wrong answer

`DataFrame.merge` defaults to `how="inner"`. So the shortest thing you can type —
`person.merge(address, on="personId")` — silently deletes exactly the rows this problem exists
to test. Knowing a library's default is the wrong default for your task is worth more than
knowing the function name.

---

# 5. Brute-Force Approach

## Intuition

Forget that joins exist. Walk the `Person` table one row at a time and, for each person, go
and search `Address` for a row with a matching `personId`. Found one? Copy out its `city` and
`state`. Found nothing? Write NULLs.

In SQL that is a **correlated scalar subquery** per output column. In pandas it is a `for` loop
over `person.iterrows()` with a boolean mask of the whole `Address` frame per iteration. They
are the same idea and they cost the same.

## Algorithm

1. For each row `p` of `Person`:
   1. Scan `Address` for rows where `personId = p.personId`.
   2. If there are none, set `city` and `state` to NULL.
   3. Otherwise take them from the matching row.
   4. Emit `(p.firstName, p.lastName, city, state)`.

**Brute-force SQL** (the correlated-subquery version):

```sql
SELECT
    p.firstName,
    p.lastName,
    (SELECT a.city  FROM Address a WHERE a.personId = p.personId) AS city,
    (SELECT a.state FROM Address a WHERE a.personId = p.personId) AS state
FROM Person AS p;
```

Note that this gets the NULL behaviour "for free" and for the wrong reason: a scalar subquery
that matches no rows evaluates to NULL, which happens to be what we want. It is worth being
uncomfortable about a requirement being satisfied by accident rather than by design.

## Python Code

```python
import pandas as pd


def combine_two_tables(person: pd.DataFrame,
                       address: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, p in person.iterrows():
        # One full re-scan of Address per person: exactly what a correlated
        # subquery does, and exactly the work the join engine avoids.
        matches = address[address["personId"] == p["personId"]]

        if len(matches) == 0:
            city, state = None, None
        else:
            city, state = matches.iloc[0]["city"], matches.iloc[0]["state"]

        rows.append({
            "firstName": p["firstName"],
            "lastName": p["lastName"],
            "city": city,
            "state": state,
        })

    return pd.DataFrame(rows, columns=["firstName", "lastName", "city", "state"])
```

## Time Complexity

Let `P` be the number of rows in `Person` and `A` the number in `Address`.

The pandas version runs `P` iterations, and each one builds a boolean mask over all `A` address
rows — so **Θ(P · A)** element comparisons, plus the per-row overhead of `iterrows`, which
materialises a `Series` object per person and is slow by a large constant even before the
asymptotics bite.

The SQL version is worse in one specific way: it has **two** subqueries, one for `city` and one
for `state`, and they are two separate correlated executions of the same lookup. Without an
index on `Address(personId)` an engine executing them literally scans `Address` twice per
person, i.e. `2 · P · A` row examinations. (A good optimiser may rewrite this into a join; a
poor one, or one facing a subquery it cannot decorrelate, will not — and you should not write
code whose complexity depends on whether the optimiser is feeling generous.)

## Space Complexity

**Θ(P)** for the output rows in both versions; the pandas loop additionally holds one mask of
`A` booleans at a time, so **Θ(P + A)** peak. Neither builds an index, which is precisely why
neither can avoid the repeated scans.

## Why This Approach Is Too Slow / Not Ideal

**The same question is asked over and over.** "Which `Address` row has `personId = X`?" is
answered from scratch `P` times (or `2P` times in the SQL version), each time by walking the
whole table. Nothing is retained between people. For a 10-million-row `Person` and a
5-million-row `Address` this is `5 × 10^13` comparisons — a query that never finishes, replacing
one that takes seconds.

**Two lookups where one would do.** `city` and `state` come from the *same row*, but the
correlated form retrieves them independently. There is no way to express "and while you're
there, also give me the state" in that shape without repeating the subquery.

**It quietly assumes something the schema does not guarantee.** A scalar subquery must return at
most one row. If a person ever has two addresses, MySQL raises
`ERROR 1242: Subquery returns more than 1 row` and the whole query fails; the pandas loop is
worse, because `matches.iloc[0]` silently keeps one arbitrary address and discards the other with
no error at all. A `LEFT JOIN` in the same situation returns two rows — which may or may not be
what you want, but it is at least a defined and visible behaviour rather than a crash or a
silent drop. The verification script asserts this divergence explicitly rather than papering
over it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The lookup. Every person triggers a full scan of `Address` asking a question of the form "give
me the row whose `personId` equals this value". Across the whole query that is `P` independent
linear searches over the same unchanged table — the relational-database version of calling
`list.index()` inside a loop.

And within a single person, the work is repeated again: two correlated subqueries retrieve two
columns of one row, so the row is located twice.

## What information do I wish I had?

> "For any `personId`, I wish I could get the matching `Address` row — the whole row, all its
> columns at once — in `O(1)`, without touching the other address rows."

Note the two halves of that wish, because they map onto two different fixes:

- *"in `O(1)`"* asks for a lookup structure keyed by `personId`.
- *"the whole row at once"* asks for the pairing to happen **once per person**, with all needed
  columns coming along, instead of once per output column.

And there is a third requirement that the wish must not break: a person with **no** match still
has to produce a row. So the lookup cannot be a filter — filtering removes rows, and we need the
non-matching ones preserved.

## What data structure or technique provides that?

**A join — and specifically a LEFT OUTER join.**

Underneath the SQL keyword, the engine's usual strategy is exactly the structure the wish asks
for. A **hash join** reads `Address` once and builds a hash table keyed on `personId`, then
streams `Person` past it, probing once per person. That is one pass over each table:
`O(P + A)` expected, with the hash table holding `A` entries. If an index exists on
`Address(personId)`, the engine can instead do an **index nested-loop join** — `P` B-tree
descents at `O(log A)` each, `O(P log A)` total, and no hash table.

The word `LEFT` is what preserves the third requirement. An inner join emits a row only when the
probe hits; a left join emits a row *always*, filling the right-hand columns with NULL when the
probe misses. That is not a workaround layered on top of the join — it is a distinct operator
with that behaviour built in, which is why no `IFNULL`, no `UNION`, and no `CASE` is needed
anywhere in the final answer.

In pandas, `DataFrame.merge` is the same operation with the same engine strategy (it hashes the
key), and `how="left"` selects the same semantics.

## What complexity does that remove?

- **Time: `Θ(P · A)` → `O(P + A)` expected** (hash join), or `O(P log A)` with an index. The
  `P` independent scans collapse into one build plus `P` constant-time probes.
- **Per-person work: two lookups → one.** Both `city` and `state` arrive from the same probe,
  because the join pairs *rows*, not columns.
- **Space: `Θ(P)` → `Θ(P + A)`.** The hash table is new memory that the brute force did not
  allocate. This is the usual time-for-space trade, and it is the only thing the join costs you.
- **Semantics: improved, not just faster.** The multi-address case goes from "MySQL error" or
  "silent data loss" to "two rows, visibly". The `NULL`-padding requirement goes from "satisfied
  by an accident of scalar-subquery evaluation" to "named explicitly by the operator".

That last bullet is the real argument. On LeetCode's five-row tables the brute force finishes
instantly and the performance argument is theatre; the reason to write the join is that it says
what you mean.

---

# 7. Optimal Approach

## Core Idea

`Person LEFT JOIN Address ON Person.personId = Address.personId`, selecting the four requested
columns in the requested order. `Person` is on the left, so its rows are the ones guaranteed to
survive; `Address` contributes `city` and `state` when it matches and NULLs when it does not.

## Why This Works

The row-preservation requirement and the LEFT JOIN's definition are the same sentence written
twice. There is no gap between what the problem asks for and what the operator does, which is
why the query needs no post-processing: no `IFNULL`, no `COALESCE`, no `UNION` with an
anti-join, no `CASE`.

The orphan-address requirement is satisfied by the *direction*: rows of the right-hand table
that match nothing are simply not emitted by a left join, which is exactly what the example
demands for `personId = 3`.

## Invariant

For every row `p` in `Person`, the result contains:

- **one row per matching `Address` row**, carrying that address's `city` and `state`; or
- **exactly one row with `city` and `state` set to NULL**, if there are no matching address rows.

No row of `Person` is ever absent, and no row of the result exists without a `Person` row behind
it. Two consequences worth being able to state:

- `len(result) >= len(Person)` always, with equality **iff** every person has at most one
  address. Under the problem's implicit assumption that is a row-count check you can assert in a
  test.
- A NULL `city` in the output is ambiguous by construction: it means either "this person has no
  address row" or "this person has an address row whose city is NULL". If you ever need to tell
  those apart, you have to select a non-nullable column from the right-hand side —
  `a.addressId IS NULL` is the standard test — because the padding NULLs and the data NULLs are
  indistinguishable once they are in the same column.

---

# 8. Step-by-Step Optimal Algorithm

1. Start from `Person` and alias it (`p`). It goes on the left because its rows must all
   survive.
2. `LEFT JOIN Address` (alias `a`) with the predicate `p.personId = a.personId`.
3. Select exactly four columns, in the order the problem names them: `p.firstName`,
   `p.lastName`, `a.city`, `a.state`.
4. Do not add a `WHERE` clause. Any condition on `a`'s columns in `WHERE` would be evaluated
   *after* the padding and would throw the NULL-padded rows away, silently converting the
   query back into an inner join.
5. Do not add `ORDER BY` — any order is accepted, and a sort is pure cost.

The pandas translation, step for step:

1. `person.merge(address, on="personId", how="left")` — `how="left"` is step 2 and is the only
   non-default argument.
2. Subset to `["firstName", "lastName", "city", "state"]` — this is step 3, and it also drops
   the `addressId` column that the merge brought along.

---

# 9. Optimal Python Solution

**MySQL — the primary deliverable:**

```sql
SELECT
    p.firstName,
    p.lastName,
    a.city,
    a.state
FROM Person AS p
LEFT JOIN Address AS a
    ON p.personId = a.personId;
```

`LEFT JOIN` is short for `LEFT OUTER JOIN`; the `OUTER` is optional in MySQL and adds nothing.
Aliasing both tables is not required — the column names do not collide — but it makes the
select list say which side each column came from, which is the thing a reviewer wants to check.

**Pandas — the LeetCode Python 3 variant:**

```python
import pandas as pd


def combine_two_tables(person: pd.DataFrame, address: pd.DataFrame) -> pd.DataFrame:
    merged = person.merge(address, on="personId", how="left")
    return merged[["firstName", "lastName", "city", "state"]]
```

Two details carry the translation. `how="left"` overrides `merge`'s default of `"inner"` and is
the single character-for-character equivalent of the `LEFT` keyword. And the column subset at
the end does the work of the SQL select list: it fixes the order (`firstName` first, which is
not `Person`'s own order) and drops `addressId`, which `merge` carried in from the right frame
and which the answer must not contain.

Unmatched rows come back as `NaN` rather than `None` in pandas' object columns. The LeetCode
grader treats both as null, but if you are writing your own assertions you have to normalise
them — `pd.isna` covers both — which the verification script does.

---

# 10. Optimal Complexity

## Time Complexity

Let `P = |Person|` and `A = |Address|`.

**Hash join (MySQL 8.0.18+, and what pandas' `merge` does): `O(P + A)` expected.** The engine
reads `Address` once, hashing each row's `personId` into a table — `A` inserts. Then it reads
`Person` once, probing with each `personId` — `P` lookups. Each insert and each probe is `O(1)`
expected, so the total is `O(P + A)` expected. As with any hash structure the bound is expected,
not worst case: pathological key collisions degrade it, and if the hash table does not fit in
`join_buffer_size` MySQL spills to disk and processes the build side in chunks, which multiplies
the probe side by the number of chunks.

**Index nested-loop join: `O(P log A)`.** With an index on `Address(personId)`, the engine can
skip the hash table and do one B-tree descent per person. Cheaper in memory, and the better plan
when `P` is small relative to `A`.

**Without either: `O(P · A / B)`** for a block nested-loop join, where `B` is how many `Person`
rows fit in the join buffer. That is the brute force with a constant-factor discount, and it is
the plan you get on an unindexed join key — which is the practical argument for
`CREATE INDEX idx_address_person ON Address(personId)`.

The pandas `merge` is `O(P + A)` expected and, unlike the `iterrows` loop, runs its inner work in
compiled code rather than the Python interpreter — so the constant factor improves by roughly two
orders of magnitude on top of the asymptotic win.

## Space Complexity

**`Θ(A)`** for the hash join's build side, plus **`Θ(P)`** for the result — so `Θ(P + A)`.
The index nested-loop plan is `Θ(1)` auxiliary beyond the index that already exists on disk.

Pandas materialises the merged frame in memory, including the `addressId` column that is
immediately discarded; on a wide `Address` table you would select the three needed columns
before merging rather than after.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, with a simple argument.** Every row of `Person` must appear
in the output, so all `P` rows must be read. Every row of `Address` might supply a `city` to some
person, so skipping one risks emitting NULLs where data existed — all `A` rows must be read.
That gives an **Ω(P + A)** lower bound, and the hash join achieves `O(P + A)` expected. There is
no sub-linear method, because the output itself has `Θ(P)` rows.

The index nested-loop plan is `O(P log A)`, which is asymptotically *worse* than the hash join
but usually faster in practice when `P` is small, because it never materialises a hash table and
reads only the index pages it needs. Which plan is better is a data-distribution question, not a
complexity question, and the point of writing declarative SQL is that you do not have to decide.

**Space: `Θ(A)` is not forced** — the indexed plan uses none. So the correct statement is "this
is the standard interview-optimal solution, and the space it uses depends on the plan the engine
picks, not on the query text".

---

# 12. Correctness Reasoning

**Every person appears.** By the definition of a left outer join, each row of the left input
contributes at least one row to the output: the matching rows if the join predicate is satisfied
by anything, and a single NULL-extended row otherwise. Since `Person` is the left input, no
person can be lost, which is the requirement the `INNER JOIN` version violates.

**Unmatched people get NULLs in exactly the right columns.** The NULL-extension applies to the
columns of the *right* input only. `firstName` and `lastName` come from `p` and are untouched;
`city` and `state` come from `a` and are the ones padded. That is precisely the required output
shape.

**Orphan addresses are excluded.** A right-hand row participates in the output only via the
predicate. A left join never emits right-hand rows that matched nothing — that is what
distinguishes it from a full outer join — so the address for `personId = 3` cannot appear.

**Matched people get their own address, not someone else's.** The predicate is equality on
`personId`, and `personId` is the primary key of `Person`, so each output row is attributable to
exactly one person. NULLs cannot create a false match: `NULL = NULL` evaluates to UNKNOWN, not
TRUE, so an `Address` row with a NULL `personId` joins to nobody and is dropped — the same
treatment as an orphan.

**Nothing is filtered after the fact.** There is no `WHERE`, so no NULL-padded row can be
removed by a predicate that evaluates to UNKNOWN on NULLs. This is the failure mode of writing
`LEFT JOIN ... WHERE a.city IS NOT NULL` or similar: the query is an inner join wearing a left
join's clothes.

**The pandas version computes the same thing.** `merge(..., how="left")` implements the same
relational operator, and the column subset reproduces the select list. The verification script
does not take this on faith: it runs both against the official example, cross-checks them
against the same SQL executed under SQLite, and differentially tests all of them on 400
randomised table pairs containing address-less people, person-less addresses, NULL cities and
empty tables.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Person with no address | Person 1 (Allen Wang), no `Address` row | `INNER JOIN` silently drops the row — the entire point of the problem | LEFT JOIN NULL-extends: `('Allen', 'Wang', NULL, NULL)` |
| Address with no person | `Address(2, 3, 'Leetcode', 'California')` | `RIGHT JOIN`, or a `FULL OUTER` emulation, invents a row with no name | A left join never emits unmatched right rows; the address vanishes |
| Nobody has an address at all | `Address` empty | `merge` on an empty frame producing zero rows, or a dtype error | Every person still comes back with NULL city and state; row count equals `|Person|` |
| `Person` empty | `Person` empty, `Address` populated | Returning the address rows, or crashing on an empty merge | Zero output rows — a left join of an empty left side is empty |
| Address exists but its `city` is NULL | `Address(1, 1, NULL, 'California')` | Using `city IS NULL` to detect "no address", which now misfires | The join still matches; the output is `(…, NULL, 'California')`. To distinguish, test `a.addressId IS NULL`, not `a.city IS NULL` |
| Two addresses for one person | `Address(1,1,…)` and `Address(2,1,…)` | Scalar subquery raises `ERROR 1242`; the pandas loop silently keeps one | LEFT JOIN emits **two** rows — defined, visible behaviour you can then decide about |
| `Address.personId` is NULL | `Address(1, NULL, 'Ghost', 'GH')` | A `NOT IN` anti-join rewrite returns nothing at all (see section 21) | `NULL = personId` is UNKNOWN, so the row joins to nobody and is dropped; the LEFT JOIN is unaffected |
| Two people with identical names | Two rows `('Ann', 'Ng')` with different `personId` | De-duplicating with `DISTINCT` and collapsing them into one row | No `DISTINCT` is used; both rows survive, joined to their own addresses |

---

# 14. Dry Run the Optimal Solution

Official example.

```text
Person                          Address
personId lastName firstName     addressId personId city           state
1        Wang     Allen         1         2        New York City  New York
2        Alice    Bob           2         3        Leetcode       California
```

A hash join builds on `Address` and probes with `Person`:

| step | action | structure state |
| ---- | ------ | --------------- |
| 1 | build: read `Address` row `(1, 2, …)` | hash table `{2: (New York City, New York)}` |
| 2 | build: read `Address` row `(2, 3, …)` | `{2: (…), 3: (Leetcode, California)}` |
| 3 | probe with person 1 (`Wang`, `Allen`) | key `1` — **miss** |
| 4 | emit | `('Allen', 'Wang', NULL, NULL)` ← NULL-extension, the row an inner join would delete |
| 5 | probe with person 2 (`Alice`, `Bob`) | key `2` — **hit** |
| 6 | emit | `('Bob', 'Alice', 'New York City', 'New York')` |
| 7 | end of `Person` | bucket `3` never probed → the Leetcode address is discarded |

Final result — two rows, matching the official output:

| firstName | lastName | city | state |
| --------- | -------- | ---- | ----- |
| Allen | Wang | Null | Null |
| Bob | Alice | New York City | New York |

Two things to read off this trace. Step 4 is the whole problem — swap `LEFT` for `INNER` and it
disappears, leaving one row. Step 7 is the asymmetry — the unprobed bucket is dropped in silence,
which is correct here and would be a bug if the requirement had been stated from the address
side.

---

# 15. How I Would Explain This While Coding

> "I'm driving from `Person`, because the requirement is one row per person no matter what, so
> `Person` has to be the preserved side of the join. That means `FROM Person LEFT JOIN Address`
> — if I wrote it the other way round with a `RIGHT JOIN` I'd have to remember to flip the table
> order too, and there's no reason to introduce that chance to get it backwards.
> The predicate is equality on `personId`. That's a primary key on the `Person` side, so each
> person contributes at most as many rows as they have addresses — one, in this data.
> Then the select list is just the four columns, and I'll write `firstName` before `lastName`
> because that's the order the output wants, not the order the table stores them in.
> The thing I'm deliberately *not* doing is adding a `WHERE` clause. Any filter on a column from
> the right-hand table runs after the NULL padding, so it would throw away exactly the rows the
> left join just went to the trouble of keeping — that's the classic way people turn a left join
> back into an inner join without noticing.
> In pandas it's the same operation: `merge` on `personId` with `how='left'`, then pick the four
> columns in order. The `how='left'` matters because `merge` defaults to an inner join, so the
> shortest thing I could type would be the wrong answer."

---

# 16. How I Should Code It in an Interview

1. Write `FROM Person AS p` first and say out loud *why* `Person` is on the left: its rows are
   the ones that must survive. Choosing the driving table is the only decision in this problem;
   make it explicitly rather than by accident of typing order.
2. Write `LEFT JOIN Address AS a ON p.personId = a.personId` — join type, table, predicate, in
   that order, so the predicate is never forgotten.
3. Write the select list **last**, and read the required column order off the problem statement
   while you type it. Do not write `SELECT *`.
4. Stop. Do not add `WHERE`, `ORDER BY`, `DISTINCT`, or `IFNULL`.
5. In pandas, type `how="left"` in the same keystroke sequence as `on="personId"` — treat it as
   part of the call, not an option you might add later.

Order-of-operations traps that actually bite here:

> **`WHERE` runs after the join, so it can undo it.** `LEFT JOIN Address a ... WHERE a.state =
> 'New York'` is an inner join: the NULL-padded rows have `a.state IS NULL`, the comparison
> evaluates to UNKNOWN, and they are filtered out. If you need a condition on the right-hand
> table *and* you want to keep unmatched left rows, the condition belongs in the `ON` clause,
> where it is applied before the padding. This is the single most common left-join bug in
> production SQL, and it is worth stating even though this problem needs no filter at all.

> **Choose the driving table before the join type, not after.** "Left or right?" is the wrong
> question. The right question is "whose rows must all survive?", and the answer determines both
> the table order and the keyword. `Address RIGHT JOIN Person` is the same query as
> `Person LEFT JOIN Address`, and both are correct — but only one of them reads the way you
> reasoned about it.

> **In pandas, set `how` before you run anything.** The default is `"inner"`, so a merge you
> forgot to configure produces plausible output with rows quietly missing, and the missing rows
> are precisely the ones the tests check.

> **Subset the columns after the merge, not before.** You need `personId` present at merge time
> to join on it, and absent from the output. Selecting the four final columns as the last step
> handles both, and also drops the `addressId` that came along for the ride.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
Person:  (1, Wang, Allen), (2, Alice, Bob)
Address: (1, 2, New York City, New York), (2, 3, Leetcode, California)
Expected: ('Allen','Wang',NULL,NULL) and ('Bob','Alice','New York City','New York')
The official example, and it tests both halves at once: person 1 must survive with NULLs
(catches INNER JOIN), and the address for personId 3 must vanish (catches RIGHT/FULL JOIN).
It also catches a swapped select list, since person 2's last name is 'Alice'.
```

```text
Person:  (1, Wang, Allen), (2, Alice, Bob)
Address: (empty)
Expected: two rows, both with NULL city and NULL state
Nobody matches anything. Catches an INNER JOIN outright, and in pandas catches a merge that
misbehaves on an empty right frame or loses the column dtypes.
```

```text
Person:  (empty)
Address: (1, 7, Oslo, Oslo)
Expected: no rows
The mirror case. Catches a solution that drives from Address, and catches a UNION-style
rewrite whose anti-join half emits something when it should not.
```

```text
Person:  (1, Wang, Allen)
Address: (1, 1, NULL, California)
Expected: ('Allen','Wang',NULL,'California')
The address exists but its city is NULL. Catches any solution that uses "city IS NULL" as a
proxy for "no address" - the row matched, and only city is null.
```

```text
Person:  (1, Wang, Allen)
Address: (1, 1, Paris, IDF), (2, 1, Lyon, ARA)
Expected (LEFT JOIN): two rows, one per address
The multi-address case. Not in LeetCode's data, but it is what separates the join from the
correlated-subquery rewrite: MySQL raises ERROR 1242 on the subquery version, and a pandas
iterrows loop silently keeps one address and drops the other.
```

The check that ties them together is a **row-count assertion**: under the problem's implicit
"at most one address per person", the output must have exactly `len(Person)` rows. That single
invariant catches an inner join (too few) and a bad join predicate producing a partial cross
product (too many) without anyone having to eyeball the data.

---

# 18. Common Interview Mistakes

- **Using `INNER JOIN`** (or a bare `JOIN`, which means inner). It produces correct-looking
  output on any data where everyone happens to have an address, so it survives casual testing
  and fails the graded case.
- **Using `merge` without `how="left"`.** The same bug, delivered by a library default.
- **Driving from the wrong table.** `Address LEFT JOIN Person` keeps every address and drops
  address-less people — the exact opposite of the requirement, and it still returns rows, so it
  looks like it worked.
- **Adding a `WHERE` clause that touches the right-hand table**, which demotes the left join to
  an inner join. Conditions on the preserved-side table are fine in `WHERE`; conditions on the
  padded side belong in `ON`.
- **`SELECT *`** — wrong column set (it includes `personId` twice and `addressId`) and wrong
  column order.
- **Swapping `firstName` and `lastName`**, which the sample data is built to punish.
- **Wrapping the output in `IFNULL(city, '')` or `COALESCE(city, 'Unknown')`.** The problem
  asks for null, not a placeholder.
- **Adding `ORDER BY`** because it feels tidier. Any order is accepted; the sort is unpaid work.
- **Adding `DISTINCT` to "be safe".** It hides duplicate-row bugs instead of revealing them,
  and it collapses two genuinely different people who share a name.
- **Reaching for a correlated subquery per column.** Two lookups per person for two columns of
  one row, plus a hard failure the moment a person has two addresses.
- **Joining on the wrong key** — `Person.personId = Address.addressId` type-checks, runs, and
  returns confident nonsense.

---

# 19. Pattern Recognition

## Main Pattern

**LEFT (OUTER) JOIN — preserve one side, pad the other with NULL.** Pick the table whose rows
must all appear, put it on the left, and let the join supply NULLs for the misses.

## What clues should make me think of it?

- The requirement contains a **conditional about absence**: "if there is no matching X, return
  null", "include customers who never ordered", "show all products, with sales where they
  exist". Anywhere the word *null* or the phrase *even if* appears in a two-table problem, the
  answer is an outer join.
- **The output row count is pinned to one table** — "one row per person", "every employee". That
  table is the preserved side.
- **The needed columns live in two tables and there is no aggregation.** No `GROUP BY` in sight
  means the answer is a plain select over a join.
- **The join key is a primary key on one side and a foreign key on the other.** That is the
  textbook shape of a one-to-many relationship, and outer joins are how you traverse it without
  losing the childless parents.

## When should I NOT use this pattern?

- When you only want the rows that **do** match. Then an inner join is correct and cheaper —
  do not use a left join "to be safe", because it changes the answer.
- When you only want the rows that **do not** match. That is an anti-join:
  `LEFT JOIN ... WHERE a.personId IS NULL`, or `NOT EXISTS`. The left join is the mechanism, but
  the pattern being applied is different and the `WHERE` clause is deliberate rather than a bug.
- When the right-hand side needs **aggregating first**. Joining then aggregating multiplies the
  left table's rows before the `SUM`, which double counts. Aggregate in a subquery, then join —
  the shape used in problem 67's alternative solution.
- When **both** sides must be preserved. That is a full outer join, which MySQL does not have;
  you emulate it with `LEFT JOIN ... UNION ... RIGHT JOIN`.

## Related pattern

**Anti-join** is this pattern with a filter on the padding: `LEFT JOIN` plus
`WHERE right.key IS NULL` gives you exactly the unmatched left rows, and it is the standard
answer to "customers who never ordered" (LC 183). **Conditional aggregation over a `GROUP BY`**
— problem 67 in this repo, *Monthly Transactions I* — is the other half of the basic SQL
toolkit: this problem is "combine rows across tables without losing any", that one is "collapse
rows within a table without losing any groups". Both fail in the same way, by silently deleting
rows that should have appeared with a null or a zero, which is the recurring lesson of
SQL problems generally.

---

# 20. Interview Follow-Ups

**"Now show only the people who have no address."**
`... LEFT JOIN ... WHERE a.personId IS NULL`. Note carefully which column you test: it must be
one that can only be NULL because of the padding. `a.city IS NULL` is wrong, because a real
address row may legitimately have a NULL city. `a.addressId` or `a.personId` are safe, since
`addressId` is a primary key and the join predicate guarantees `a.personId` is non-NULL on any
matched row.

**"What if a person can have several addresses and you want just one?"**
Decide the rule first — lowest `addressId`, most recent, a preferred flag — then implement it as
a join against a subquery that picks the winner per person
(`GROUP BY personId` with `MIN(addressId)`), or with `ROW_NUMBER() OVER (PARTITION BY personId
ORDER BY addressId)` filtered to `= 1` in MySQL 8. Do not silently rely on `LIMIT 1` inside a
correlated subquery: it hides the ambiguity instead of resolving it.

**"Add the person's most recent order total as well."**
Aggregate before joining: build a derived table
`SELECT personId, SUM(total) AS spend FROM Orders GROUP BY personId` and `LEFT JOIN` that. If
you join `Orders` directly and aggregate afterwards, each person's address row is duplicated once
per order and any address-level aggregate is inflated. This is the fan-out trap and it is the
most common follow-up to any join question.

**"Write it without `LEFT JOIN`."**
See section 21 — inner join `UNION ALL` an anti-join. Useful as a demonstration that you know
what the operator expands to, useless as production code.

**"Now make it fast on 50 million people."**
`CREATE INDEX idx_address_person ON Address(personId)` so the engine can use an index
nested-loop join, and select only the columns you need so the index can be covering. Then check
the plan with `EXPLAIN` — if you see a block nested-loop join, the index is not being used and
you want to know why before you tune anything else.

**"What changes in PostgreSQL / SQLite?"**
Nothing in this query — `LEFT JOIN` is standard SQL and behaves identically in all three. The
verification for this problem in fact runs the very same statement text under SQLite. What does
differ across engines is NULL-safe equality (`<=>` in MySQL, `IS NOT DISTINCT FROM` in
PostgreSQL, `IS` in SQLite), which matters the moment you join on a nullable column.

---

# 21. Alternative Optimal Approach

**Spell the left join out: inner join, `UNION ALL` the unmatched rows padded with NULL.**

```sql
SELECT p.firstName, p.lastName, a.city, a.state
FROM Person AS p
INNER JOIN Address AS a
    ON p.personId = a.personId

UNION ALL

SELECT p.firstName, p.lastName, NULL AS city, NULL AS state
FROM Person AS p
WHERE NOT EXISTS (
    SELECT 1 FROM Address a WHERE a.personId = p.personId
);
```

- Time: two passes over `Person` and two over `Address` instead of one each — the same
  `O(P + A)` class, roughly double the I/O, and `UNION ALL` (not `UNION`) so no de-duplicating
  sort is added on top.
- Space: same order, but the engine now materialises two intermediate results.

This is exactly what a left join *is*, and writing it once is a genuinely good way to understand
the operator: matched rows, plus unmatched left rows extended with NULLs. It is also strictly
worse code — twice the length, twice the scans, and the column list is repeated, so a change to
the select list has to be made in two places or the query breaks.

There is one trap in it that is worth the price of admission. Writing the anti-join with
`NOT IN` instead of `NOT EXISTS`:

```sql
WHERE p.personId NOT IN (SELECT a.personId FROM Address a)
```

is a correctness bug the moment any `Address.personId` is NULL. `x NOT IN (1, NULL)` evaluates to
UNKNOWN rather than TRUE, so the anti-join half returns **zero rows** and every address-less
person silently vanishes from the output. The verification script pins this down: with a single
`Address(1, NULL, 'Ghost', 'GH')` row, the `LEFT JOIN` and the `NOT EXISTS` version both return
Allen Wang with NULLs, and the `NOT IN` version returns nothing at all.

The lesson to carry forward is not "avoid `NOT IN`" but the more useful one: **the left join
version has no NULL semantics to get wrong, because it never compares against a set.** That is
the strongest argument for preferring the operator over its expansion — not performance, but the
absence of a place to make this class of mistake.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** LEFT OUTER JOIN — put the table whose rows must all survive on the left; the engine
NULL-pads the misses
**Brute Force:** Correlated scalar subquery per output column (SQL), or `iterrows` plus a boolean
mask over `Address` per person (pandas)
**Brute Time:** Θ(P · A), doubled in the SQL version because `city` and `state` are two separate
correlated lookups of the same row
**Bottleneck:** "Which address row has this `personId`?" is answered from scratch once per
person, over the same unchanged table, with nothing retained between people
**Key Insight:** "Return null when there is no match" is not an edge case — it is the definition
of an outer join, so the operator is chosen the moment you read that sentence; the only decision
left is which side to preserve
**Optimal Algorithm:** `FROM Person p LEFT JOIN Address a ON p.personId = a.personId`, selecting
`firstName, lastName, city, state`; in pandas
`person.merge(address, on="personId", how="left")` then subset those four columns
**Optimal Time:** O(P + A) expected for a hash join; O(P log A) with an index on
`Address(personId)`
**Optimal Space:** Θ(A) for the hash build side plus Θ(P) output; Θ(1) auxiliary on the indexed
plan
**Invariant:** Every `Person` row yields one output row per matching address, or exactly one
NULL-padded row if there are none — so `len(result) >= len(Person)`, with equality iff each
person has at most one address
**Main Edge Case:** A person with no address row (Allen Wang) must appear with NULL city and
state — the row `INNER JOIN` deletes
**Main Coding Trap:** A `WHERE` clause on a right-hand column runs *after* the NULL padding and
silently turns the left join back into an inner join; and pandas' `merge` defaults to
`how="inner"`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.sql` files,
no Python files, no notebooks. A search by problem title, by LeetCode slug
(`combine-two-tables`), by normalised filename and by folder name found no implementation to
compare against.

If code appears here later, four checks settle it, in this order: (a) is the join `LEFT` and is
`Person` the left-hand table — those are two separate things to get right, since
`Address LEFT JOIN Person` is also syntactically fine and answers the opposite question;
(b) is there a `WHERE` clause referencing a column from `Address`, which would quietly demote it
to an inner join; (c) does the select list name exactly `firstName, lastName, city, state`, in
that order, with no `SELECT *`, no `IFNULL`, and no `DISTINCT`; and (d) for a pandas version,
is `how="left"` present — the default is `"inner"`, so its absence is the same bug as (a) with
nothing on screen to point at.
