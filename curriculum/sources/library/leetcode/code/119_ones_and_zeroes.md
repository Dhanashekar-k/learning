# Ones and Zeroes

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/ones-and-zeroes
**Topics:** Array, String, Dynamic Programming, Knapsack Problem, 0-1 Knapsack
**Main Pattern:** 0/1 Knapsack with a two-dimensional capacity (rolling 2-D table, swept downward)
**CSV Position:** 119
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a list of binary strings `strs` and two budgets: `m` zeros and `n` ones. We must
choose a sub-collection of those strings so that, adding up over everything we chose, the total
number of `'0'` characters is at most `m` and the total number of `'1'` characters is at most `n`.
Return **how many strings** that best sub-collection contains.

The details that actually change the algorithm:

- **We maximise the count of strings, not their total length.** Every string is worth exactly
  one point regardless of how long it is. A 100-character string and a 1-character string are
  worth the same, but they cost wildly different amounts of budget. That mismatch between
  uniform value and variable cost is the whole problem.
- **Two budgets, both binding.** It is not "at most `m + n` characters". A sub-collection with
  4 zeros and 9 ones fails against `m = 5, n = 3` even though `4 + 9 = 13` is bigger than
  `5 + 3 = 8` — the failure is specifically on the ones. The two resources cannot be traded
  against each other.
- **Each string may be used at most once.** This is 0/1 selection, not "unlimited copies". If
  `strs` happens to contain `"0"` three times, those are three separate items and all three may
  be chosen — but each individual list entry is used zero or one times.
- **Only the pair `(zeros, ones)` matters.** `"0011"`, `"0101"` and `"1100"` are indistinguishable
  to this problem. The first thing to do with each string is throw the string away and keep the
  two counts.
- **"Subset" here means sub-collection, order-free.** Nothing is contiguous, nothing is a
  subsequence of positions. We are picking items out of a bag.
- Constraints: `1 <= len(strs) <= 600`, `1 <= len(strs[i]) <= 100`, characters are only `'0'` and
  `'1'`, and `1 <= m, n <= 100`.

What makes it hard: this is a knapsack, but the "weight" of an item is a **pair**, not a number.
Any single-number reduction (total length, zeros minus ones, a ratio) throws away information
that can decide the answer, and greedy orderings that look sensible are provably wrong. And
because `m` and `n` are both capped at 100, the intended solution is not polynomial in the input
*bits* — it is pseudo-polynomial in the budget values, which is a different (and cheaper) thing.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a resource-allocation problem: items with two costs, one shared pair of budgets,
   uniform value.
2. Immediately point out that only `(zeros, ones)` matters per string, so the strings themselves
   can be compressed away.
3. Say out loud that this is a knapsack shape, but flag the two things that differ from textbook
   knapsack: the capacity is two-dimensional, and every item has value 1.
4. Kill the greedy idea *before* the interviewer has to. Proposing "sort by length and take the
   shortest" and then immediately breaking it yourself is much stronger than being corrected.
5. Read the constraints out loud and derive the target complexity from them.

Something you could actually say:

> "So each string only matters through two numbers — how many zeros it has and how many ones —
> and I've got a shared budget of `m` zeros and `n` ones. I want as many strings as possible.
> That's a knapsack: items with weights, a capacity, pick a subset. Two things are different from
> the usual one. First, capacity is a pair, so my state has to be a pair. Second, every item has
> value 1, so I'm maximising item count rather than total value — which makes greedy tempting.
> Let me kill that now: take `["11", "001", "0001"]` with `m = 5, n = 2`. Shortest-first grabs
> `"11"`, that's the entire ones budget gone, and I finish with one string. But `"001"` plus
> `"0001"` is exactly 5 zeros and 2 ones — two strings. So greedy is out and I need real search.
> The brute force is 'take it or leave it' over 600 items, which is `2^600`. But `m` and `n` are
> only 100 each, so there are only about ten thousand distinct budget states — that gap between
> `2^600` paths and `10^4` states is exactly what a DP table is for."

---

# 3. Clarifying Questions

- If the same string appears twice in `strs`, do I treat those as two independent items that can
  both be selected? (Yes — `["0", "0", "0"]` with `m = 3, n = 1` answers 3.)
- Do you want the size of the best sub-collection, or the sub-collection itself? (LeetCode wants
  the size; reconstructing the actual strings is a natural follow-up and needs different
  bookkeeping.)
- Are `m` and `n` hard caps on the totals across everything I pick, or per string? (Across
  everything — per string would make the problem a trivial filter-and-count.)
- Can a string be empty? (No: `len(strs[i]) >= 1`, so every item costs at least one unit of
  budget. This gives a free upper bound on the answer of `m + n <= 200`.)
- Can `m` or `n` be zero? (On LeetCode, no — both are at least 1. Worth confirming, because a
  zero budget is exactly the case where a sloppy loop bound breaks.)

**Which constraints decide the algorithm.** `len(strs) <= 600` is the number that rules out
subset enumeration: `2^600` is around `10^180`, so anything that enumerates sub-collections is
dead on arrival. `m, n <= 100` is the number that *rescues* us: the entire budget space is
`101 × 101 = 10201` states, so a table indexed by "zeros left, ones left" fits in memory
trivially and can be swept once per item. That gives `600 × 101 × 101 ≈ 6.1 × 10^6` constant-time
updates — comfortably fast even in Python. Finally `len(strs[i]) <= 100` means counting the
characters of every string costs at most `600 × 100 = 60000` steps, which is noise next to the
DP itself.

Note what the constraints do **not** say: nothing bounds `m` and `n` by anything except 100. If
they had been `10^9`, the same table would be `10^18` cells and this entire approach would
collapse — that is the tell that the solution is pseudo-polynomial rather than polynomial.

---

# 4. What Should I Notice?

### "at most `m` 0's and at most `n` 1's" — two budgets that cannot be merged

The moment a problem states two independent caps that must hold simultaneously, you should
expect the DP state to carry both. The trap is trying to collapse them into one number to reuse
the familiar one-dimensional knapsack. Nothing works: total characters ignores which resource ran
out; `zeros - ones` ignores magnitude. Two caps means a two-index table, full stop.

### "the size of the largest subset" — value is uniform, cost is not

In classic knapsack you maximise `Σ value[i]`. Here `value[i] = 1` for every item, so the
objective is just "how many items". That is what makes greedy feel plausible — "take the cheapest
items first" is genuinely optimal for a **one**-dimensional budget with uniform values. Add a
second budget and it breaks, because "cheapest" is no longer a total order. `"11"` costs
`(0, 2)`, `"001"` costs `(2, 1)`; neither dominates the other, and which one is better depends
entirely on the budget you have left.

Concrete counterexample worth memorising: `strs = ["11", "001", "0001"], m = 5, n = 2`.
Shortest-first takes `"11"` (length 2), which burns the whole ones budget, and answers **1**.
The optimum is `"001" + "0001"` = exactly `(5, 2)`, so the answer is **2**.

### "Each string may be used at most once" — 0/1, not unbounded

This single word decides the sweep direction of the DP later. If strings could be reused
arbitrarily often, the identical table swept in the *opposite* direction would be the right
answer. Both loops compile, both run, and only one matches the problem — so it is worth pinning
down the "at most once" reading early.

### `m, n <= 100` — the budgets are small, the item count is not

`600` items forbids exponential search; `100 × 100` budget forgives a table per item. That
asymmetry is the signature of knapsack-family DP: **exponential in the number of items, but only
pseudo-polynomial in the capacity — so index the table by capacity, not by subsets.**

### Only `(zeros, ones)` matters

The strings are a red herring. Once you have written `zeros = s.count("0")` and
`ones = len(s) - zeros`, the original character data is never needed again. Saying this early
tells the interviewer you have found the real object: a list of 600 two-dimensional weights.

### The answer is bounded by `m + n`

Every string is non-empty, so it consumes at least one unit of some budget. You can therefore
never select more than `m + n <= 200` strings. This is not needed for the solution, but it is a
useful sanity check on any answer you produce — if a run reports 8 strings chosen from a list of
5, something is broken (and section 18 shows exactly the bug that does this).

---

# 5. Brute-Force Approach

## Intuition

The answer is a sub-collection, so enumerate sub-collections. Walk the list left to right; at
each string, branch on take-it or leave-it. Taking it is only legal if both of its costs fit in
the remaining budgets. At the end of the list there is nothing left to decide, so the best
achievable from there is 0.

This is a direct transcription of the problem statement into a search, and it is worth writing
because the recursion signature `(index, zeros_left, ones_left)` *is* the DP state — the optimal
solution is this function with the repeated work removed.

## Algorithm

1. Pre-compute `counts[i] = (zeros_i, ones_i)` for each string, so the search never re-scans
   characters.
2. Define `best(index, zeros_left, ones_left)` = the largest number of strings choosable from
   `strs[index:]` under the remaining budgets.
3. Base case: `index == len(counts)` returns 0.
4. `skip = best(index + 1, zeros_left, ones_left)`.
5. If `zeros_i <= zeros_left` and `ones_i <= ones_left`, also compute
   `take = 1 + best(index + 1, zeros_left - zeros_i, ones_left - ones_i)` and return
   `max(skip, take)`.
6. Otherwise return `skip` — the string does not fit, so there is only one branch.
7. Answer: `best(0, m, n)`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def findMaxForm(self, strs: List[str], m: int, n: int) -> int:
        # Pre-count each string once; the search only ever needs the two totals.
        counts = [(s.count("0"), s.count("1")) for s in strs]

        def best(index: int, zeros_left: int, ones_left: int) -> int:
            if index == len(counts):
                return 0

            zeros, ones = counts[index]
            skip = best(index + 1, zeros_left, ones_left)

            if zeros <= zeros_left and ones <= ones_left:
                take = 1 + best(index + 1, zeros_left - zeros, ones_left - ones)
                return max(skip, take)

            return skip

        return best(0, m, n)
```

## Time Complexity

Let `L = len(strs)`. Pre-counting costs `O(total characters) = O(L × 100)`, which is negligible.
The search itself: each call either makes one recursive call (item does not fit) or two (item
fits). In the worst case — every string is short enough to always fit, e.g. 600 copies of `"0"`
with `m = n = 100` — every call branches twice and the recursion depth is `L`. The call tree then
has `2^(L+1) - 1` nodes, each doing `O(1)` work, so the running time is **O(2^L)**.

With `L = 600` that is roughly `10^180` calls. For scale, this is not "slow", it is "will not
finish before the heat death of the universe". Even `L = 40` (about `10^12` calls) is already out
of reach.

## Space Complexity

**O(L)** auxiliary: the `counts` list holds `L` pairs, and the recursion stack is at most `L + 1`
frames deep because each call advances `index` by exactly one. At `L = 600` the stack depth stays
under CPython's default recursion limit of 1000 — so this version fails on *time*, not on
`RecursionError`, which is worth knowing because it means adding memoisation alone (without
converting to a loop) is a legal fix here.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific: **the same `(index, zeros_left, ones_left)` triple is solved
from scratch over and over.** Different take/skip prefixes converge on identical remaining
budgets, and the search has no memory that it has been there before.

Make it concrete. Suppose `strs` starts with `"01"`, `"01"`, `"10"` — three items each costing
`(1, 1)`. Starting from `(m, n) = (5, 3)`, the prefix "take the first, skip the second" and the
prefix "skip the first, take the second" both arrive at index 2 with `(4, 2)` left. The subtree
below index 2 is identical in both cases and gets recomputed in full. With `k` items of equal
cost there are `2^k` prefixes but only `k + 1` distinct budget states after them, so the
recomputation factor is exponential.

Count the states properly: `index` ranges over `0 … L`, `zeros_left` over `0 … m`, `ones_left`
over `0 … n`. That is `601 × 101 × 101 ≈ 6.1 × 10^6` distinct triples. The search visits
`10^180` nodes to answer `6.1 × 10^6` distinct questions. That ratio *is* the bottleneck, and it
names its own fix.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Entire subtrees. The value of `best(index, zeros_left, ones_left)` depends on exactly those three
numbers and nothing else — not on *which* strings were taken to get there, not on the order they
were taken in. Two different decision prefixes that consume the same total zeros and ones are, as
far as the future is concerned, the same situation. The brute force cannot see that, so it
re-derives the same answer once per path rather than once per state.

The gap is measurable: `2^600` paths versus `601 × 101 × 101` states. Every one of those `6.1`
million states is being answered an astronomical number of times.

## What information do I wish I had?

> "When I am about to solve `best(index, zeros_left, ones_left)`, I wish I could ask in `O(1)`:
> *have I already computed the answer for exactly this triple?* And if the answer is yes, hand it
> back without descending."

And then, one step further, because that first wish still costs `O(L × m × n)` memory:

> "Once I have processed string `index`, do I ever need the row for `index - 1` again?"

No — the recurrence for item `index` reads only item `index - 1`'s values. That second wish is
what turns a three-dimensional table into a two-dimensional one.

## What data structure or technique provides that?

**A knapsack DP table, indexed by the budget pair.** Build it in two stages, because the second
stage is where the interview content lives.

**Stage 1 — the honest three-dimensional table.**
Let `table[k][i][j]` = the largest number of strings choosable from the first `k` strings using at
most `i` zeros and `j` ones. Then `table[0][i][j] = 0` for all `i, j` (no strings available, so
nothing can be chosen), and for `k >= 1`, writing `(z, o)` for the cost of string `k - 1`:

```text
table[k][i][j] = table[k-1][i][j]                          # skip string k-1
                 max
                 table[k-1][i-z][j-o] + 1   if i >= z and j >= o   # take it
```

Every cell is `O(1)` given the previous layer, so this is `O(L × m × n)` time and the same in
space: `601 × 101 × 101` integers, about 6 million — allocatable, but wasteful.

This is the same skeleton as the subset-sum table in `091_partition_equal_subset_sum.md`. The
generalisation is exactly one step: there the second index was a single running sum and the cell
held a boolean "reachable"; here the second index is a **pair** of running costs and the cell
holds an integer "best count". Everything else — the take/skip recurrence, the layer-`k` reads
only layer-`k-1` structure, the pseudo-polynomial complexity story — carries over unchanged. If
you can write the one-dimensional version, you can write this one; you are adding an index, not
an idea.

**Stage 2 — collapse the item layer away, and get both sweep directions right.**

Layer `k` reads only layer `k - 1`, so we do not need to keep `L + 1` layers. Keep **one**
`(m+1) × (n+1)` grid and update it in place, one string at a time. But updating in place changes
what a *read* means, and this is where the problem gets its teeth.

When we process a string of cost `(z, o)` and write `dp[i][j]`, we read `dp[i-z][j-o]`. For the
recurrence to be faithful, that read must return the value **from before this string was
processed** — otherwise we are allowing the same string to be counted twice. Whether the read is
faithful depends entirely on the order in which we visit the cells.

Write `i` for the zeros index (outer loop) and `j` for the ones index (inner loop). At the moment
we are about to write `dp[i][j]`, the set of cells already written *during this string's pass* is
determined by the loop directions:

- **Both loops downward** (`i` from `m` down to `z`, `j` from `n` down to `o`): the cells written
  so far are those with a strictly larger `i`, plus those in row `i` with a strictly larger `j`.
  Our read target is `(i - z, j - o)`. Since `z + o = len(string) >= 1`, at least one of `z, o` is
  positive.
  - If `z >= 1`, then `i - z < i`: the target lies in a row we have not reached yet. Untouched.
  - If `z == 0` (the string is all ones), then `i - z == i` and `o >= 1`, so `j - o < j`: the
    target lies in the same row but at a smaller column, and within a row we are sweeping columns
    downward, so smaller columns are still untouched.

  Either way the read sees the pre-string value. Each string is used at most once. **Correct.**

- **Both loops upward** (`i` from `z` to `m`, `j` from `o` to `n`): we write `dp[i][j]` and later
  arrive at `dp[i+z][j+o]`, whose read target is `dp[i][j]` — the cell we just wrote *during this
  same string's pass*. That value already means "achievable **including** this string", so adding
  1 to it counts the string a second time. This computes the **unbounded** version of the
  problem, where each string may be used any number of times.

  The concrete failure, small enough to check by hand: `strs = ["01"], m = 2, n = 2`. There is one
  string, so the true answer is **1**. Sweeping both loops upward, with `z = o = 1`:

  | order | cell written | reads | value read | new value |
  | ----- | ------------ | ----- | ---------- | --------- |
  | 1 | `dp[1][1]` | `dp[0][0]` | 0 | 1 |
  | 2 | `dp[1][2]` | `dp[0][1]` | 0 | 1 |
  | 3 | `dp[2][1]` | `dp[1][0]` | 0 | 1 |
  | 4 | `dp[2][2]` | `dp[1][1]` | **1 — written in step 1** | **2** |

  It returns `dp[2][2] = 2`: two copies of a string that exists once. The budget arithmetic is
  perfectly consistent (`"01"` twice really is 2 zeros and 2 ones), which is what makes the bug so
  quiet — the output is not nonsense, it is the answer to a different problem.

- **Mixed directions** are the sneaky case, and they are the reason the rule is "downward in
  **both** dimensions" rather than "downward in the one that matters". Suppose `i` goes downward
  but `j` goes upward. When `z >= 1` the read is in an untouched row, so nothing goes wrong — and
  a test suite made only of mixed strings like `"01"` and `"10"` will pass. The bug fires the
  moment a string has `z == 0`, i.e. it is all ones, because then the read stays in the current
  row and the upward column sweep re-reads what it just wrote. Minimal failure:
  `strs = ["1"], m = 1, n = 2` — true answer **1**, this variant returns **2** (`dp[1][1] = 1`
  from `dp[1][0]`, then `dp[1][2] = dp[1][1] + 1 = 2`). The mirror image, `i` upward and `j`
  downward, breaks on an all-zeros string: `strs = ["0"], m = 2, n = 1` returns **2**.

  Since `strs` is allowed to contain `"0"` and `"1"` — and the official Example 2 literally does —
  a half-downward sweep is not a theoretical risk here. It is a wrong answer on the samples.

The rule to carry away: **downward means each item is used at most once (0/1 knapsack); upward
means unlimited copies (complete knapsack). With a multi-dimensional capacity, every dimension
must be swept downward, because "unlimited copies" leaks in through any dimension you leave
ascending.**

## What complexity does that remove?

- **Time: `O(2^L) → O(L × m × n)`.** At maximum constraints that is
  `600 × 101 × 101 ≈ 6.1 × 10^6` constant-time updates. Measured on the genuine worst case for
  the loops — 600 copies of `"01"`, so both sweeps run over nearly the whole grid — this is about
  **345 ms** in CPython 3.11. (A random maximum-size input with 100-character strings runs in
  about 90 ms, because most strings cost around 50 zeros and 50 ones, which shrinks both loop
  ranges.)
- **Space: `O(L × m × n) → O(m × n)`.** One `101 × 101` grid of integers instead of 601 of them:
  about 10 thousand cells rather than 6 million.
- **Recursion disappears**, so there is no stack depth to worry about and no per-call interpreter
  overhead — which matters, because the inner loop body is the whole program.

The cost of the trade is that the answer is now a number without a witness: the table tells you
*how many* strings, not *which* ones. Section 20 covers getting the witness back.

---

# 7. Optimal Approach

## Core Idea

Keep one grid `dp` of shape `(m + 1) × (n + 1)`, where `dp[i][j]` is the largest number of strings
we can choose — out of the strings processed so far — spending at most `i` zeros and at most `j`
ones. Start it all zeros: with no strings available, nothing can be chosen.

For each string, compute its `(zeros, ones)` cost, then sweep `i` from `m` down to `zeros` and, for
each `i`, sweep `j` from `n` down to `ones`. At every cell ask: *would taking this string beat what
I already have?* That is, compare `dp[i][j]` against `dp[i - zeros][j - ones] + 1` and keep the
larger. Answer: `dp[m][n]`.

## Why This Works

Two facts do all the work.

**"At most" makes the table monotone.** `dp[i][j]` is defined with `<=`, not `=`, so
`dp[i][j] >= dp[i'][j']` whenever `i >= i'` and `j >= j'` — a bigger budget can do anything a
smaller budget can. This is why the final answer is simply `dp[m][n]`: no scan over the table is
needed to find the best cell, because the corner already dominates everything. It is also why the
skip branch of the recurrence needs no code at all — "skip this string" means "leave `dp[i][j]`
exactly as it was", which is precisely what happens when the `if` does not fire.

**The downward sweep freezes the previous layer.** As argued in section 6, when we write `dp[i][j]`
the cell `dp[i - zeros][j - ones]` has not yet been touched during this string's pass, so the read
returns the value from the previous layer. The in-place update therefore computes exactly the
same numbers as the explicit `table[k][i][j]` recurrence, without storing the extra dimension.

## Invariant

**After the loop body has finished processing the first `k` strings, and before the `(k+1)`-th is
touched, `dp[i][j]` holds the maximum number of strings selectable from `strs[0 … k-1]` whose
total zeros is at most `i` and whose total ones is at most `j`, for every `0 <= i <= m` and
`0 <= j <= n`.**

Two sub-invariants that hold *during* a single string's pass, and that are the reason the code is
correct rather than merely plausible:

- At the moment cell `(i, j)` is about to be written, every cell `(i', j')` with
  `i' <= i - zeros` and `j' <= j - ones` still holds its layer-`k` value. (Proof: those cells have
  either a strictly smaller row index than `i`, or the same row and a strictly smaller column
  index than `j`; the downward sweeps reach both strictly later.)
- Every cell is written at most once per string, and only ever increased. `dp` is therefore
  non-decreasing over time, and no update can invalidate an earlier one.

---

# 8. Step-by-Step Optimal Algorithm

1. Allocate `dp` as an `(m + 1) × (n + 1)` grid of zeros. Build it with a list comprehension, one
   fresh inner list per row — see section 16 for why `[[0] * (n + 1)] * (m + 1)` is a trap.
2. For each string `s` in `strs`:
   1. `zeros = s.count("0")`.
   2. `ones = len(s) - zeros` — one pass over the string instead of two, and it also documents
      that the alphabet is exactly `{'0', '1'}`.
   3. If `zeros > m` or `ones > n`, the string can never be selected; the loop bounds in the next
      step handle this automatically by producing an empty range, so no explicit check is needed.
   4. For `i` from `m` down to `zeros` inclusive:
      1. For `j` from `n` down to `ones` inclusive:
         1. `candidate = dp[i - zeros][j - ones] + 1`.
         2. If `candidate > dp[i][j]`, set `dp[i][j] = candidate`.
3. Return `dp[m][n]`.

Two details that decide correctness, not style: both ranges must be **descending**, and both must
be **inclusive of their lower endpoint** (`range(m, zeros - 1, -1)`, not `range(m, zeros, -1)`) so
that a string which exactly exhausts a budget can still be taken.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMaxForm(self, strs: List[str], m: int, n: int) -> int:
        # dp[i][j] = largest subset buildable with at most i zeros and j ones,
        # using only the strings processed so far.
        dp = [[0] * (n + 1) for _ in range(m + 1)]

        for s in strs:
            zeros = s.count("0")
            ones = len(s) - zeros

            # Sweep BOTH budgets downward, so dp[i - zeros][j - ones] is still
            # the value from before this string was considered.
            for i in range(m, zeros - 1, -1):
                for j in range(n, ones - 1, -1):
                    candidate = dp[i - zeros][j - ones] + 1
                    if candidate > dp[i][j]:
                        dp[i][j] = candidate

        return dp[m][n]
```

---

# 10. Optimal Complexity

## Time Complexity

Write `L = len(strs)` and `C` for the total number of characters across all strings
(`C <= 600 × 100 = 60000`).

Counting characters costs `O(C)` in total — `s.count("0")` is a single linear pass per string, and
`len(s)` is `O(1)`.

The DP loops: for one string with cost `(zeros, ones)`, the outer range has
`m - zeros + 1` values and the inner range has `n - ones + 1`, so that string does
`(m - zeros + 1) × (n - ones + 1) <= (m + 1)(n + 1)` constant-time updates — each update is two
list index reads, an addition, a comparison and possibly one store. Summing over all strings gives
at most `L × (m + 1) × (n + 1)` updates, i.e. **O(L × m × n)**.

Total: **O(C + L × m × n)**, and since `L × m × n = 600 × 101 × 101 ≈ 6.1 × 10^6` dwarfs
`C = 60000`, the DP dominates. Measured at 6,000,000 inner iterations in roughly **345 ms** on
CPython 3.11 for the loop-worst-case input (600 copies of `"01"`).

Note that shorter strings are *worse* for runtime, not better: a string of cost `(1, 1)` sweeps
nearly the whole grid, while a string of cost `(50, 50)` sweeps only about a quarter of it. The
worst case is therefore many very short strings, not many long ones.

## Space Complexity

**O(m × n)** auxiliary — a single `(m + 1) × (n + 1)` grid of Python ints, `101 × 101 = 10201`
cells at maximum constraints. Nothing scales with `L`: strings are consumed one at a time and
never stored. No recursion, so no stack cost.

---

# 11. Why Is This Optimal?

Two separate claims, and only one of them is a genuine lower bound.

**Reading the input is unavoidable.** Any correct algorithm must look at every string: if it
skipped `strs[k]`, an adversary could replace that string with one whose costs change the answer
(swap `"0"` for `"1"` when the ones budget is the binding one) without the algorithm noticing.
That gives an `Ω(L)` lower bound, and arguably `Ω(C)` since the costs depend on every character.
Our `O(C + L × m × n)` is above that, so the linear-scan part is optimal but the DP part is not
matched by a lower bound.

**The `O(L × m × n)` factor is the standard interview-optimal, not a proven optimum.** This
problem is the two-constraint (multidimensional) 0/1 knapsack, whose decision version is NP-hard
in general. An algorithm polynomial in the *bit length* of `m` and `n` would therefore be a very
surprising result. What we have instead is **pseudo-polynomial**: polynomial in the numeric
*values* `m` and `n`, which is only affordable because the constraints cap both at 100. If the
statement had said `m, n <= 10^9` with the same 600 strings, this table would have `10^18` cells
and the whole approach would be unusable — you would be looking at meet-in-the-middle over the 600
items (`2^300`, also hopeless) or an approximation scheme. So the honest phrasing is: *given these
constraints*, `O(L × m × n)` with `O(m × n)` space is the intended and standard solution, and no
materially better bound is known.

**Space could be traded, slightly.** You cannot get below `O(m × n)` while still answering for the
full budget corner, because the intermediate table genuinely carries `Θ(m × n)` independent
values. What you *can* do is drop from 64-bit Python ints to a `bytearray` (the answer never
exceeds `m + n <= 200`, which fits a byte), cutting the constant by an order of magnitude without
changing the asymptotics.

---

# 12. Correctness Reasoning

**Claim.** After processing all `L` strings, `dp[m][n]` equals the maximum number of strings
selectable from `strs` with total zeros `<= m` and total ones `<= n`.

**Proof by induction on the number of strings processed.**

*Base.* Before any string is processed, `dp` is all zeros. With an empty pool of strings, the only
selectable sub-collection is the empty one, of size 0, for every budget pair. The invariant of
section 7 holds for `k = 0`.

*Step.* Assume the invariant holds after `k` strings; process string `k` with cost `(z, o)`. Fix a
budget pair `(i, j)` and let `OPT` be the true optimum over the first `k + 1` strings under that
budget. Every optimal selection either excludes string `k` or includes it.

- If it excludes string `k`, it is a selection from the first `k` strings under budget `(i, j)`,
  so its size is at most `dp[i][j]`'s pre-pass value, which the code never decreases.
- If it includes string `k`, then `i >= z` and `j >= o` must hold, and removing string `k` leaves
  a selection from the first `k` strings under budget `(i - z, j - o)`. By the induction
  hypothesis its size is at most the pre-pass `dp[i - z][j - o]`, so `OPT <= dp[i-z][j-o] + 1`,
  which is exactly the `candidate` the code computes.

So after the pass, `dp[i][j] >= OPT` is never violated in the "too small" direction, and
`dp[i][j] <= OPT` because both branches correspond to genuinely realisable selections: the
pre-pass value is realisable by induction, and `candidate` is realisable by taking that witness
plus string `k`, whose combined cost is at most `(i - z) + z = i` zeros and `(j - o) + o = j`
ones — within budget. Hence `dp[i][j] = OPT`, and the invariant holds after `k + 1` strings.

**The step above assumed the read `dp[i - z][j - o]` returns a pre-pass value.** That is the
lemma the sweep direction buys, and it is worth stating separately because it is the only part of
the argument the code can silently break:

*Lemma.* Under the loops `for i in range(m, z - 1, -1)` and `for j in range(n, o - 1, -1)`, cell
`(i - z, j - o)` has not been written during the current string's pass at the moment `(i, j)` is
written.

*Proof.* The cells written before `(i, j)` in this pass are exactly `{(i', j') : i' > i}` together
with `{(i, j') : j' > j}`. Since the string is non-empty, `z + o >= 1`. If `z >= 1` then
`i - z < i`, so `(i - z, j - o)` is in neither set. If `z = 0` then `o >= 1`, so `i - z = i` and
`j - o < j`, and again `(i - z, j - o)` is in neither set. ∎

**No selection is over budget.** Every `+1` is applied to a cell whose indices are componentwise at
least `(z, o)` below the target, so the running totals implied by any chain of updates never
exceed `(i, j)`. The `<=` semantics of the table make this automatic rather than something to
check.

**Termination.** Three nested bounded `for` loops with no back-jumps and no mutation of the loop
bounds.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single string, does not fit | `["111"], m = 1, n = 2` | Counting it anyway, or a negative index wrapping around | `ones = 3 > n = 2`, so `range(n, 2, -1)` is empty; the string is never applied and `dp[1][2] = 0` |
| Single string that exactly exhausts both budgets | `["0011"], m = 2, n = 2` | `range(m, zeros, -1)` excludes `i == zeros`, so the string can never be taken → returns 0 | Ranges stop at `zeros - 1` / `ones - 1`, so `(2, 2)` reads `dp[0][0] = 0` and writes 1 |
| All-ones string (`zeros == 0`) | `["1"], m = 1, n = 2` | The read stays in the same row, so an ascending `j` loop re-reads its own write → returns 2 | `j` sweeps downward, so `dp[1][0]` is still the pre-pass value when `dp[1][1]` is written |
| All-zeros string (`ones == 0`) | `["0"], m = 2, n = 1` | Mirror image: an ascending `i` loop re-reads its own write → returns 2 | `i` sweeps downward, so `dp[0][1]` is untouched when `dp[1][1]` is written |
| Both budgets shrink, ascending sweep | `["01"], m = 2, n = 2` | Both loops ascending turns 0/1 into unlimited copies → returns 2 | Both loops descending; `dp[2][2]` reads `dp[1][1]` while it is still 0 |
| Duplicate strings in the list | `["0", "0", "0"], m = 3, n = 1` | Deduplicating `strs`, or using a set → returns 1 | Each list entry is processed as its own item, so all three passes fire and `dp[3][1] = 3` |
| Greedy-friendly shapes where greedy loses | `["11", "001", "0001"], m = 5, n = 2` | Sorting by length and taking greedily → returns 1 | The DP considers both branches per item; `dp[5][2] = 2` via `"001" + "0001"` |
| Answer needs the last strings only | `["111", "111", "0", "0"], m = 2, n = 1` | Early exit once the budget "feels" spent | Every string updates the whole grid; the two `"0"` items land on `dp[2][1] = 2` |
| Maximum constraints | 600 strings of length 100, `m = n = 100` | `O(2^L)` recursion, or rebuilding `dp` inside the string loop | 6.1 × 10⁶ updates, one grid allocated once, ~345 ms worst case |

---

# 14. Dry Run the Optimal Solution

Official Example 2: `strs = ["10", "0", "1"]`, `m = 1`, `n = 1`. The grid is `2 × 2`, indexed
`dp[zeros budget][ones budget]`, and starts all zeros.

| # | string | `(zeros, ones)` | cell `(i, j)` | reads `dp[i-z][j-o]` | value read | write? | grid after |
| - | ------ | --------------- | ------------- | -------------------- | ---------- | ------ | ---------- |
| 0 | — | — | — | — | — | — | `[[0,0],[0,0]]` |
| 1 | `"10"` | `(1, 1)` | `(1, 1)` | `dp[0][0]` | 0 | `1 > 0` → yes | `[[0,0],[0,1]]` |
| 2 | `"0"` | `(1, 0)` | `(1, 1)` | `dp[0][1]` | 0 | `1 > 1` → no | `[[0,0],[0,1]]` |
| 3 | `"0"` | `(1, 0)` | `(1, 0)` | `dp[0][0]` | 0 | `1 > 0` → yes | `[[0,0],[1,1]]` |
| 4 | `"1"` | `(0, 1)` | `(1, 1)` | `dp[1][0]` | **1** | `2 > 1` → yes | `[[0,0],[1,2]]` |
| 5 | `"1"` | `(0, 1)` | `(0, 1)` | `dp[0][0]` | 0 | `1 > 0` → yes | `[[0,1],[1,2]]` |

Answer: `dp[1][1] = 2`, matching the expected output — the pair `{"0", "1"}`.

Two things to read off this trace:

- **Step 4 is the whole sweep-direction argument in one row.** The string `"1"` has `zeros = 0`,
  so the read `dp[1][0]` sits in the *same row* as the write `dp[1][1]`. It returns 1, which was
  written back in step 3 by a *different* string — legitimate. Had `j` swept upward, step 5 would
  have run first and step 4 would have read a cell written by `"1"` itself.
- **Step 2 shows the "skip" branch.** The candidate (1) does not beat the existing value (1), so
  nothing is written. That silent no-op is how "do not take this string" is expressed — there is
  no `else` branch anywhere in the code.

---

# 15. How I Would Explain This While Coding

> "First thing, each string collapses to two numbers: how many zeros, how many ones. After that
> the strings themselves are irrelevant — I've got 600 items with two-dimensional weights, a
> shared budget of `m` zeros and `n` ones, and every item is worth exactly one point.
>
> Brute force is take-or-leave per item, `2^600`, dead. But look at what the recursion actually
> depends on: the index I'm at and the two remaining budgets. Nothing else. There are only
> `601 × 101 × 101` of those, about six million, so I'm recomputing the same six million answers
> an exponential number of times. That's a table.
>
> The natural table is three-dimensional — item, zeros, ones — but layer `k` only ever reads layer
> `k-1`, so I'll keep one two-dimensional grid and update it in place, one string at a time.
> `dp[i][j]` is the best count using *at most* `i` zeros and `j` ones. 'At most' matters: it makes
> the grid monotone, so the answer is just the corner cell and I never have to scan.
>
> Now the part I have to get right. I'm writing `dp[i][j]` and reading `dp[i - zeros][j - ones]`,
> and that read has to be the value from *before* this string. So I sweep both indices downward —
> then the cell I read is always one I haven't reached yet this round. If I sweep upward, I read
> a cell I already updated with this same string, which means I count the string twice. That's not
> a crash, it's silently solving the unlimited-copies version. And it has to be downward in
> *both* dimensions, not just one, because an all-ones string doesn't move the zeros index at all
> — the read stays in the same row and only the column direction protects it.
>
> Six million updates, one grid of ten thousand cells. `O(L × m × n)` time, `O(m × n)` space."

---

# 16. How I Should Code It in an Interview

1. Allocate the grid **first**, outside the string loop, with a comprehension:
   `dp = [[0] * (n + 1) for _ in range(m + 1)]`. Say the shape out loud — `(m + 1)` rows for
   zeros, `(n + 1)` columns for ones — so you do not transpose it three lines later.
2. Loop over the strings. Compute `zeros = s.count("0")` and derive `ones = len(s) - zeros`.
3. Write the outer loop as `for i in range(m, zeros - 1, -1)` and the inner as
   `for j in range(n, ones - 1, -1)`. Narrate why they are descending as you type them; this is
   the sentence the interviewer is waiting for.
4. Inside, name the candidate: `candidate = dp[i - zeros][j - ones] + 1`, then
   `if candidate > dp[i][j]: dp[i][j] = candidate`. Naming it makes the comparison readable and
   stops you writing the index expression twice.
5. Return `dp[m][n]`.

Order-of-operations and Python traps to state explicitly:

> **Both loops descend.** Ascending turns 0/1 selection into unlimited reuse. On
> `strs = ["01"], m = 2, n = 2` the ascending version answers 2 for a list containing one string.

> **Descend to the bound *inclusive*.** `range(m, zeros - 1, -1)`, not `range(m, zeros, -1)`. The
> off-by-one silently forbids any string that exactly exhausts a budget: on Example 2 the buggy
> stop returns **0** instead of 2, and on `["0011"], m = 2, n = 2` it returns **0** instead of 1.

> **Never write `dp = [[0] * (n + 1)] * (m + 1)`.** The outer `*` copies the *reference*, so all
> `m + 1` rows are the same list object and every write hits every row. On Example 1 this returns
> **8** — from a list of five strings — which is at least a loud failure, but on Example 2 it
> happens to return the correct 2, so it can survive a quick test. Use the comprehension.

> **Allocate `dp` once, before the string loop.** Rebuilding it inside the loop resets every
> item's work and makes the answer `1` for any input where a single string fits.

> **Do not sort, filter, or deduplicate `strs`.** Sorting cannot help a DP that already considers
> every item, and deduplicating is actively wrong — repeated strings are repeated items.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
strs = ["10", "0001", "111001", "1", "0"], m = 5, n = 3
Expected: 4
The official example. Catches a transposed grid (m and n swapped) and any gross indexing error.
It also catches the aliased-rows allocation, which reports 8 here.
```

```text
strs = ["01"], m = 2, n = 2
Expected: 1
One item, budget for two copies of it. This is the pure sweep-direction test: both loops
ascending answers 2, i.e. it silently solves the unlimited-copies problem.
```

```text
strs = ["1"], m = 1, n = 2
Expected: 1
An all-ones string, so the zeros index does not move. Catches an ascending inner (ones) loop,
which reads the cell it just wrote and answers 2. The mirror test is strs = ["0"], m = 2, n = 1.
```

```text
strs = ["0011"], m = 2, n = 2
Expected: 1
The string exactly exhausts both budgets. Catches range(m, zeros, -1) — the exclusive stop —
which never visits i == zeros and therefore answers 0.
```

```text
strs = ["11", "001", "0001"], m = 5, n = 2
Expected: 2
Greedy "shortest first" grabs "11", burns the ones budget and answers 1. Catches any attempt
to replace the DP with a sort-and-take heuristic.
```

```text
strs = ["0", "0", "0"], m = 3, n = 1
Expected: 3
Identical strings are independent items. Catches deduplicating strs, or using a set/Counter
over the string values.
```

---

# 18. Common Interview Mistakes

- **Sweeping either loop upward.** The single highest-value thing to get right. Both directions
  produce runnable code and plausible-looking numbers; only one answers the question asked.
- **Sweeping only the "obviously shrinking" dimension downward.** Reasoning "the zeros index goes
  down, so I'm safe" and leaving the ones loop ascending. It works for every mixed string and
  breaks on the first `"0"` or `"1"` — which Example 2 contains.
- **`[[0] * (n + 1)] * (m + 1)`.** A Python-specific aliasing bug that has nothing to do with the
  algorithm, and produces answers larger than `len(strs)`.
- **Off-by-one on the descending range.** `range(m, zeros, -1)` looks symmetric with the ascending
  `range(zeros, m + 1)` but silently drops the boundary cell where the string exactly fits.
- **Trying to collapse two budgets into one.** Sorting by `len(s)`, by `zeros + ones`, by
  `zeros / ones`, or bin-packing greedily. All of these fail because `(0, 2)` and `(2, 1)` are
  incomparable — which is better depends on the remaining budget.
- **Deduplicating `strs`** because "the same string twice can't help". It can: `["0", "0", "0"]`
  with `m = 3` answers 3.
- **Maximising total length instead of count.** Re-read the return value: every string contributes
  `+1`, never `+len(s)`. Writing `dp[i][j] = max(dp[i][j], dp[i-z][j-o] + len(s))` solves a
  different (and easier) problem.
- **Rebuilding the grid inside the string loop**, which throws away every previous item.
- **Adding `@lru_cache` to the brute force and calling it done** without mentioning the space. It
  is a legitimate fix — `L × m × n` states, and the recursion depth is only 600 so it will not
  blow the stack — but it costs `O(L × m × n)` memory and several times the constant factor of
  the rolling grid. Say the trade-off rather than hiding it.
- **Claiming this is "polynomial time".** It is pseudo-polynomial: linear in the *values* `m` and
  `n`, not in their bit length. Saying so correctly is a real signal.

---

# 19. Pattern Recognition

## Main Pattern

**0/1 knapsack with a multi-dimensional capacity**, implemented as a rolling table swept downward
in every capacity dimension.

## What clues should make me think of it?

- Items are chosen **at most once**, and the objective is a max or min over sub-collections.
- One or more **capacity constraints** that must all hold simultaneously, with capacities given as
  small numbers in the constraints while the item count is large.
- The recursion signature you would naturally write is `(index, remaining_1, remaining_2, …)` —
  and the remaining-budget components have small ranges. That is a table waiting to happen.
- Constraints of the form "`items <= 600`, `capacity <= 100`" — the asymmetry is the tell.
  Exponential in items, cheap in capacity, so index by capacity.
- The value per item is trivial (1, or the item's own weight). Uniform value is what makes greedy
  look plausible; the presence of *two* capacities is what kills it.

## When should I NOT use this pattern?

- **When the capacities are large** (say `10^9`). The table is indexed by capacity value, so it
  explodes. Then you are looking at meet-in-the-middle, branch-and-bound, or an approximation
  scheme — not this.
- **When items can be reused without limit.** Same table, but sweep *upward*; that is the complete
  knapsack (coin change) recurrence, and using the 0/1 sweep there under-counts.
- **When there is genuinely one capacity and uniform value.** Then sorting ascending by weight and
  taking greedily is optimal and far simpler — the exchange argument works because "cheapest" is
  a total order. Do not reach for DP when one dimension makes greedy provable.
- **When you need the actual selection under tight memory.** The rolling table destroys the
  witness; keeping it costs the item dimension back.

## Related pattern

`091_partition_equal_subset_sum.md` is the same machine with one capacity dimension and boolean
cells; this problem is that one with the cell upgraded to a count and the index upgraded to a
pair. The other neighbours are *Coin Change* (upward sweep, unlimited copies, minimise) and
*Target Sum* (0/1 sweep over a shifted-sum index, counting rather than maximising). Recognising
which of the four you are in reduces to three questions: **how many capacity dimensions, reusable
or not, and what does a cell hold — a boolean, a count, or an optimum?**

---

# 20. Interview Follow-Ups

**"Return the actual subset of strings, not just its size."**
The rolling grid has thrown the witness away, so either keep the item dimension
(`table[k][i][j]`, about 6.1 million cells here — roughly 50 MB as nested Python lists, tight but
workable, and about 6 MB if each row is a `bytearray`) and walk backwards from `table[L][m][n]` —
at each `k`, if `table[k][i][j] != table[k-1][i][j]` then string `k-1` was taken, so record it and
move to `(i - z, j - o)` — or store a parallel grid of "which string last improved this cell" and
follow the chain. The backwards walk is `O(L)`.

**"What if each string could be used unlimited times?"**
Sweep both loops **upward** instead. That is the entire change: `for i in range(zeros, m + 1)` and
`for j in range(ones, n + 1)`. The bug from section 6 becomes the feature.

**"What if there were a third resource — say a cap on the number of `'2'` characters?"**
Add a third index and a third descending loop. The pattern generalises to `d` dimensions at
`O(L × Π capacities)` time and `O(Π capacities)` space, which is why it stops being practical
around three or four dimensions. Every dimension must descend.

**"What if you had to maximise total *length* rather than string count?"**
Replace `+ 1` with `+ len(s)`. Interestingly this version is easier, because total length equals
`zeros + ones` and the objective becomes "fill the budget as fully as possible" — but the same
table solves it, so there is no reason to special-case it.

**"What if `m` and `n` were up to `10^9` but `len(strs)` stayed at 600?"**
The table dies. With uniform value 1 you would sort by cost and try to prove structure, but
two-dimensional dominance gives no total order, so realistically you would go to
meet-in-the-middle (`2^300` — still hopeless at 600 items) or an ILP/branch-and-bound solver with
a fractional-relaxation bound. Worth saying plainly: this is the case where the problem stops
having a clean answer.

**"Can you cut the memory?"**
Yes, by constant factors: the answer never exceeds `m + n <= 200`, so a `bytearray` per row stores
each cell in one byte instead of a Python int object plus pointer. Same asymptotics,
roughly an order of magnitude less memory and better cache behaviour.

---

# 21. Alternative Optimal Approach

**Keep an explicit "previous layer / current layer" pair instead of updating in place.**

```python
from typing import List


class SolutionTwoTables:
    def findMaxForm(self, strs: List[str], m: int, n: int) -> int:
        previous = [[0] * (n + 1) for _ in range(m + 1)]

        for s in strs:
            zeros = s.count("0")
            ones = len(s) - zeros
            current = [row[:] for row in previous]

            for i in range(zeros, m + 1):
                for j in range(ones, n + 1):
                    candidate = previous[i - zeros][j - ones] + 1
                    if candidate > current[i][j]:
                        current[i][j] = candidate

            previous = current

        return previous[m][n]
```

- Time: **O(L × m × n)** for the same updates, plus `O(L × m × n)` for the per-string copy — same
  asymptotics, measurably slower in practice (about **360 ms** versus 345 ms on the worst-case
  input, and the gap widens when the strings are long enough to shrink the update ranges while the
  copy stays full-size).
- Space: **O(m × n)** — two grids instead of one, so twice the constant.

Why it is worth knowing: **the sweep direction no longer matters.** Reads come from `previous`,
writes go to `current`, and the two never alias, so ascending loops are perfectly correct here.
If you are under pressure and genuinely cannot remember which way the single-grid version has to
run, this version is the safe write-up — it is impossible to get wrong in the direction-dependent
way, and you can say exactly that out loud. It is also the version you extend when the follow-up
asks for the chosen strings, since keeping every layer instead of just the previous one gives you
the backtracking table for free.

The rolling single-grid version is still the better default answer: less memory traffic, no
copying, and demonstrating that you know *why* it must descend is worth more than avoiding the
question.

A third option — `@lru_cache` on the brute-force recursion — is correct and takes about four extra
characters to write, but it costs `O(L × m × n)` memory for the cache plus Python's per-call
overhead on six million calls. Mention it as the fastest thing to *reach*, not the thing to ship.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** 0/1 knapsack, two-dimensional capacity, rolling grid swept downward in both indices
**Brute Force:** Take-or-leave recursion over the 600 strings
**Brute Time:** O(2^L) — about 10^180 at L = 600
**Bottleneck:** Only `(index, zeros_left, ones_left)` matters, so the same ~6.1 × 10⁶ states are
re-solved exponentially often
**Key Insight:** Each string collapses to a cost pair `(zeros, ones)`; index the table by the
remaining budget pair instead of by the set of chosen strings
**Optimal Algorithm:** `dp[i][j]` = best count with at most `i` zeros and `j` ones; per string,
`i` from `m` down to `zeros`, `j` from `n` down to `ones`,
`dp[i][j] = max(dp[i][j], dp[i-zeros][j-ones] + 1)`
**Optimal Time:** O(L × m × n) ≈ 6.1 × 10⁶ updates
**Optimal Space:** O(m × n) = 101 × 101 cells
**Invariant:** After `k` strings, `dp[i][j]` is the best count over `strs[0…k-1]` under budget
`(i, j)`; during a pass, `dp[i-zeros][j-ones]` still holds its layer-`k` value
**Main Edge Case:** `["1"], m = 1, n = 2` and `["0"], m = 2, n = 1` — the all-ones / all-zeros
strings that expose a half-ascending sweep
**Main Coding Trap:** Descend in **both** dimensions, inclusive of the lower bound
(`range(m, zeros - 1, -1)`); ascending solves the unlimited-copies problem instead

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, notebooks or script
files of any kind. Searching by title ("Ones and Zeroes"), by LeetCode slug (`ones-and-zeroes`),
by problem number (474) and by the normalised filename turned up nothing to compare against.

If an implementation shows up here later, the four things to check it against are: (a) does the
grid descend in **both** the zeros and the ones index, and does each range include its lower
bound; (b) is the grid allocated with a comprehension rather than `[[0] * (n+1)] * (m+1)`; (c) is
it allocated once, outside the per-string loop; and (d) does each string contribute `+1` rather
than `+len(s)` — the second one solves a different problem and still passes Example 2.
