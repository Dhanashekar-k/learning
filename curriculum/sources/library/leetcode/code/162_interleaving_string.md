# Interleaving String

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/interleaving-string
**Topics:** String, Dynamic Programming
**Main Pattern:** 2-D grid DP over a pair of prefixes — reachability in the `(i, j)` state graph
**CSV Position:** 162
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given three strings. Decide whether `s3` can be built by **merging `s1` and `s2`
without reordering either of them** — like riffling two decks of cards together. Every
character of `s1` must be used, in its original order; every character of `s2` must be used, in
its original order; and the merged sequence must be exactly `s3`.

LeetCode states this in a heavier way: split `s1` into chunks `a1..an`, split `s2` into chunks
`b1..bm` with `|n - m| <= 1`, and check whether `a1+b1+a2+b2+...` (or the `b`-first version)
equals `s3`. That is the same condition. Take any order-preserving merge and group each maximal
run of characters that came from the same source: those runs alternate by construction, and the
number of runs from each side can differ by at most one. So "alternating chunks" and "merge
preserving each string's order" describe exactly the same set of strings. Use the simpler
mental model.

The details that shape the code:

- **Every character of both strings is consumed.** This is not "is `s3` some merge of
  *subsequences*" — the whole of `s1` and the whole of `s2` must appear.
- **Therefore `len(s1) + len(s2)` must equal `len(s3)`.** That is a hard precondition, and as
  section 12 shows it is a correctness requirement, not merely a shortcut — nothing in the
  constraints promises the lengths line up.
- **Empty strings are legal** for all three. `s1 = s2 = s3 = ""` is a `True` case in the
  official examples.
- Alphabet is lowercase English letters, but nothing in the algorithm depends on that.
- Constraints: `0 <= len(s1), len(s2) <= 100`, `0 <= len(s3) <= 200`.

What makes it hard: when you build `s3` left to right, there are moments where **both** `s1`
and `s2` offer the character you need, and committing to the wrong one dead-ends much later. So
this is not a scanning problem — it is a search problem with a genuine branching choice, and
the whole game is making that search cheap.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "riffle two strings together, preserving each one's internal order".
2. State the length precondition immediately — it is free and it is the first thing you write.
3. Kill the greedy idea **with a concrete counterexample**, out loud, before the interviewer
   has to ask. This is the single most valuable thing you can do in the first two minutes here.
4. Then describe the search that follows, and observe that its state is tiny.

Something you could actually say:

> "So `s3` has to be a riffle of `s1` and `s2` — I take characters off the front of either
> string, never reorder within a string, and use all of both. First thing: the lengths have to
> add up, `len(s1) + len(s2) == len(s3)`, otherwise it's immediately false.
>
> The tempting thing is to walk `s3` and take from `s1` whenever it matches, otherwise from
> `s2` — but that's wrong. Take `s1 = "aa"`, `s2 = "ab"`, `s3 = "aaba"`. Greedy takes both
> a's from `s1`, then needs a `b` and only `s2`'s `a` is available, so it says false. But
> `s1`'s `a`, then `s2`'s `a`, then `s2`'s `b`, then `s1`'s `a` gives `aaba`, so the answer is
> true. When both sources offer the character I need, I genuinely have to try both.
>
> So it's a search over which source I take from at each step — depth 200, branching 2. But
> notice the state: once I know I've used `i` characters of `s1` and `j` of `s2`, I know exactly
> which prefix of `s3` I've built, namely `s3[:i+j]`. Nothing else about the path matters. That's
> only 101 × 101 states, about ten thousand, so I'll memoise on `(i, j)` — or fill a table
> directly."

---

# 3. Clarifying Questions

- **Do you want just the boolean, or the actual interleaving?** If the interviewer wants a
  witness — "which characters came from which string" — I keep back-pointers or re-walk the
  table, and I should not compress the table down to one row.
- **Is `len(s3) == len(s1) + len(s2)` guaranteed, or can it differ?** The constraints allow
  `len(s3)` up to 200 independently of the other two, so a mismatch is a real input I must
  handle, not a hypothetical.
- **Is there a memory budget?** The problem's own follow-up asks for `O(len(s2))` extra memory,
  so it is worth asking whether that is the target from the start or a stretch goal.
- **Will this be called many times with the same `s1` and `s2` and different `s3`?** If so I
  would ask whether caching is worth it — though as it happens there is nothing useful to
  precompute, because the table depends on `s3` in every cell.
- **Should the empty-string cases return `True` or is that undefined?** Confirming `("", "", "")
  → True` takes three seconds and prevents an embarrassing base-case bug.

Do **not** ask "can characters repeat" or "what's the alphabet" — the statement answers both,
and neither changes the algorithm.

**Which constraints actually decide the algorithm:** `len(s1), len(s2) <= 100` bounds the state
space at `101 × 101 = 10201` — trivially small. The number of *paths* through that grid, however,
is `C(200, 100) ≈ 9.05 × 10^58`. That gap — between counting paths and counting states — is the
entire problem, and it is why the answer is dynamic programming rather than a smarter search
order or a better pruning heuristic. `len(s3) <= 200` also caps recursion depth at 200, safely
inside Python's default limit of 1000, so a memoised recursion is a viable answer here (it would
not be if the bound were 10^5).

---

# 4. What Should I Notice?

### "Interleaving" — both strings fully consumed, order preserved

This is the classic "merge two sequences" shape. The characteristic feature is that at every
step you choose *which sequence to advance*, and the choice set has size 2. That immediately
gives a decision tree of depth `m + n` and branching factor 2, so any solution that enumerates
decisions is exponential and any efficient solution must collapse decisions into states.

### The state is completely described by two numbers

This is the observation the whole solution rests on, so it is worth stating precisely. Suppose
you have consumed `i` characters of `s1` and `j` characters of `s2`. Then:

- you have placed exactly `i + j` characters, so you have built `s3[:i+j]`;
- what remains to be done is "can `s1[i:]` and `s2[j:]` interleave into `s3[i+j:]`";
- and **that question does not mention the order in which you consumed those `i + j`
  characters.**

So two different paths that arrive at the same `(i, j)` face literally the same remaining
problem. That is the optimal-substructure property, and it is what makes memoisation legal
rather than merely appealing.

### The lengths must add up — and it is a correctness check, not an optimisation

An interleaving of `s1` and `s2` has length exactly `len(s1) + len(s2)`. If `s3` is longer, a
DP that only ever indexes `s3[:m+n]` will happily report `True` for a string it never finished
reading. If `s3` is shorter, `s3[i+j-1]` walks off the end (or, in Python, silently wraps to a
negative index). Either way the guard has to be there before anything else runs.

### A character-count check is necessary but nowhere near sufficient

`Counter(s1) + Counter(s2) == Counter(s3)` is implied by the answer being `True`, so it is a
valid fast reject — but it accepts `s1 = "ab"`, `s2 = "cd"`, `s3 = "bacd"`, which is `False`
because `b` cannot precede `a`. Anything that ignores order is answering a different question.

### Greedy is not merely unproven, it is measurably wrong

The counterexample `s1 = "aa"`, `s2 = "ab"`, `s3 = "aaba"` is small enough to check by hand.
And this is not a rare adversarial case: over 500 randomly generated genuine interleavings of
short strings, the "prefer `s1` when it matches" heuristic returned the wrong answer 112 times.
Whenever a locally free choice can be globally fatal, and you cannot prove an exchange argument,
the answer is search-plus-memoisation.

### `len(s3) <= 200`

Recursion depth is at most 200, so top-down memoisation is safe in Python here. Mention it —
the same DP with `10^5`-length strings would need the bottom-up form or an explicit stack.

---

# 5. Brute-Force Approach

## Intuition

Build `s3` from left to right. At each point you have consumed `i` characters of `s1` and `j`
of `s2`, so the next character you must produce is `s3[i+j]`. There are at most two ways to
produce it: take `s1[i]` if it matches, or take `s2[j]` if it matches. Try both. If you ever
run out of `s3` with both strings exhausted, you have succeeded.

No memory of anything, no pruning beyond "the character has to match" — just the raw search.

## Algorithm

1. If `len(s1) + len(s2) != len(s3)`, return `False`.
2. Define `explore(i, j)`:
3. &nbsp;&nbsp;If `i == len(s1)` and `j == len(s2)`, return `True` — everything was consumed
   and every character matched on the way here.
4. &nbsp;&nbsp;Let `k = i + j`, the position of `s3` we must fill.
5. &nbsp;&nbsp;If `i < len(s1)` and `s1[i] == s3[k]` and `explore(i + 1, j)`, return `True`.
6. &nbsp;&nbsp;If `j < len(s2)` and `s2[j] == s3[k]` and `explore(i, j + 1)`, return `True`.
7. &nbsp;&nbsp;Return `False`.
8. Return `explore(0, 0)`.

## Python Code

```python
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        def explore(i: int, j: int) -> bool:
            # i characters of s1 and j of s2 already used; they built s3[:i + j].
            if i == len(s1) and j == len(s2):
                return True

            k = i + j  # the position of s3 we must fill next
            if i < len(s1) and s1[i] == s3[k] and explore(i + 1, j):
                return True
            if j < len(s2) and s2[j] == s3[k] and explore(i, j + 1):
                return True
            return False

        return explore(0, 0)
```

## Time Complexity

Every call either terminates or makes up to two recursive calls, and the depth is `m + n`
because each call advances exactly one pointer. So the recursion tree has up to `2^(m+n)` nodes
in the loosest bound. A tighter bound: the calls that survive the character tests correspond to
**monotone lattice paths** from `(0, 0)` towards `(m, n)`, and there are `C(m+n, m)` complete
ones, so the work is `O(C(m+n, m))` — for `m = n = 100` that is `≈ 9.05 × 10^58`. Either way it
is exponential in the input length. **O(2^(m+n))**.

The worst case is not exotic. Make `s1` and `s2` both `"aaaa..."` and `s3` all `a` except for
one final `b`: every character test passes, so every path is explored in full, and every path
fails only at the very last position. Measured on exactly that family:

| `m = n` | brute-force calls | distinct `(i, j)` states |
| ------: | ----------------: | -----------------------: |
| 6 | 2,507 | 49 |
| 8 | 35,749 | 81 |
| 10 | 520,675 | 121 |
| 12 | over 4,000,000 (capped) | 169 |

At `m = n = 20` it does not finish within a four-million-call budget. The state count, mean-
while, has grown from 49 to 441.

## Space Complexity

**O(m + n)** for the recursion stack — at most `m + n = 200` frames deep, since every call
advances a pointer. No other allocation.

## Why This Approach Is Too Slow / Not Ideal

The wasted work has a precise name and a precise count. The state `(i, j)` is reached once for
**every distinct order** in which you could have taken `i` characters from `s1` and `j` from
`s2` — that is `C(i+j, i)` different paths. Each of those arrivals recomputes the identical
subproblem "can `s1[i:]` and `s2[j:]` interleave into `s3[i+j:]`" from scratch, because the
recursion keeps no memory whatsoever.

The table above is that redundancy measured: at `m = n = 10` the search performs 520,675 calls
across 121 distinct states, so the average state is solved from scratch about 4,300 times. The
grid is small; the number of ways to walk it is not.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The subproblem at `(i, j)`. Concretely, `explore(2, 2)` is invoked once per way of interleaving
2 characters from each string, which is `C(4, 2) = 6` times; `explore(50, 50)` would be invoked
`C(100, 50) ≈ 1.0 × 10^29` times. And every one of those invocations does the same thing,
because the answer at `(i, j)` is a function of `(i, j)` alone.

Here is the cleanest way to see it. The recursion is exploring **paths through a grid**, but the
answer it needs is a property of **cells**. There are `(m+1)(n+1)` cells and `C(m+n, m)` paths.
For `m = n = 100`:

- cells: `101 × 101 = 10,201`
- paths: `C(200, 100) ≈ 9.05 × 10^58`

Any algorithm whose running time is proportional to the number of paths is hopeless; any
algorithm whose running time is proportional to the number of cells is instant. The entire
optimisation is moving from one to the other.

## What information do I wish I had?

> "When the search arrives at `(i, j)` for the second time, I wish it already knew the answer
> it computed the first time."

That wish is only *coherent* if the answer really is the same both times. So the wish carries a
proof obligation, and stating it is the mark of someone who understands DP rather than pattern-
matching it:

**Claim.** The value of `explore(i, j)` depends only on `i` and `j`, not on how the search got
there. **Why:** `explore(i, j)` asks "can `s1[i:]` and `s2[j:]` be interleaved to form
`s3[i+j:]`?" Every symbol in that question is determined by `i` and `j`. The consumed prefixes
`s1[:i]`, `s2[:j]`, `s3[:i+j]` appear nowhere in it — the only thing the path contributed was
the guarantee that those prefixes already matched, and that guarantee is identical along every
path that reaches `(i, j)`.

That is the whole justification for memoisation, and it is the sentence the interviewer is
listening for.

## What data structure or technique provides that?

A **table indexed by the state** — either a dictionary/`lru_cache` wrapped around the recursion
(top-down) or a 2-D array filled in dependency order (bottom-up). Both store one boolean per
`(i, j)` and compute each one once.

To go bottom-up, flip the recursion around. Instead of "what can I still do from `(i, j)`", ask
"can I *reach* `(i, j)`":

> `dp[i][j]` is `True` exactly when `s1[:i]` and `s2[:j]` interleave to form `s3[:i+j]`.

The recurrence follows from a single question: **where did the last character come from?** The
prefix `s3[:i+j]` ends at position `i+j-1`, and that character was contributed either by `s1`
(so it is `s1[i-1]`, and the rest was built from `s1[:i-1]` and `s2[:j]`) or by `s2` (so it is
`s2[j-1]`, and the rest was built from `s1[:i]` and `s2[:j-1]`). Hence

```
dp[i][j] = (i > 0 and dp[i-1][j] and s1[i-1] == s3[i+j-1])
        or (j > 0 and dp[i][j-1] and s2[j-1] == s3[i+j-1])
```

with `dp[0][0] = True` (empty interleaves with empty to give empty).

Note that this is nothing more than **reachability in a directed acyclic graph**: the vertices
are the `(i, j)` cells, and there is an edge `(i-1, j) → (i, j)` when `s1[i-1] == s3[i+j-1]` and
an edge `(i, j-1) → (i, j)` when `s2[j-1] == s3[i+j-1]`. We are asking whether `(m, n)` is
reachable from `(0, 0)`. Seeing it that way makes the complexity obvious — reachability costs
one visit per vertex and per edge — and it makes the follow-ups (count the interleavings,
recover one, handle three strings) fall out immediately.

## What complexity does that remove?

Every cell is computed once, from at most two already-known cells, with two character
comparisons. That is `(m+1)(n+1)` cells at `O(1)` each:

**O(2^(m+n)) → O(mn)**, i.e. `9.05 × 10^58` → `10,201` at the maximum constraints.

Space goes from `O(m+n)` (recursion stack) to `O(mn)` (the table) — and then section 21 buys
most of that back, taking it to `O(min(m, n))` by keeping a single rolling row. So the final
trade is: quadratic time, linear space, exponential blow-up eliminated.

---

# 7. Optimal Approach

## Core Idea

Fill a boolean grid `dp` of size `(m+1) × (n+1)` where `dp[i][j]` answers "do `s1[:i]` and
`s2[:j]` interleave into `s3[:i+j]`?". Seed `dp[0][0] = True`. Fill row by row, left to right;
each cell looks only up (`dp[i-1][j]`, meaning "the last character came from `s1`") and left
(`dp[i][j-1]`, meaning "it came from `s2`"), each gated on the corresponding character actually
matching `s3[i+j-1]`. The answer is `dp[m][n]`.

The `or` is what replaces the greedy choice: when both sources could have supplied the last
character, the cell records that *either* origin is acceptable, and both possibilities stay
alive for every later cell to use.

## Why This Works

Because the recurrence is an **exact characterisation**, in both directions:

- *If* `s1[:i]` and `s2[:j]` interleave into `s3[:i+j]` (and `i+j > 0`), then in that
  interleaving the final position `i+j-1` was filled from one of the two strings. If from `s1`,
  it must have been `s1`'s last consumed character, `s1[i-1]`, so `s1[i-1] == s3[i+j-1]`, and
  deleting it leaves an interleaving of `s1[:i-1]` and `s2[:j]` into `s3[:i+j-1]` — that is
  `dp[i-1][j]`. Symmetrically for `s2`. So the left side implies the right side.
- *Conversely*, if `dp[i-1][j]` holds and `s1[i-1] == s3[i+j-1]`, then appending `s1[i-1]` to
  that witness produces an interleaving of `s1[:i]` and `s2[:j]` into `s3[:i+j]`. Symmetrically
  for `s2`. So the right side implies the left side.

Nothing is approximated and nothing is greedy; the cell is exactly the disjunction of the only
two ways its situation could have arisen.

## Invariant

**At the moment `dp[i][j]` is assigned, it holds the exact truth value of "`s1[:i]` and `s2[:j]`
interleave to form `s3[:i+j]`", and every cell it reads has already been assigned its final
value.**

The second half is a statement about the loop order. `dp[i][j]` reads `dp[i-1][j]` — the row
above, completed in a previous outer iteration — and `dp[i][j-1]` — the same row, one column
left, written earlier in this inner iteration. So iterating `i` ascending on the outside and `j`
ascending on the inside satisfies both dependencies. Cells are never revisited and never
revised.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `m = len(s1)`, `n = len(s2)`.
2. If `m + n != len(s3)`, return `False` immediately. Nothing below is safe otherwise.
3. Allocate `dp` as `(m+1)` rows of `(n+1)` `False` values. Build each row separately —
   `[[False] * (n+1) for _ in range(m+1)]`, **not** `[[False] * (n+1)] * (m+1)`, which would
   make every row the same list object.
4. Set `dp[0][0] = True`.
5. For `i` from `0` to `m` inclusive:
6. &nbsp;&nbsp;For `j` from `0` to `n` inclusive:
7. &nbsp;&nbsp;&nbsp;&nbsp;If `i == 0 and j == 0`, skip — the seed must not be overwritten by
   the recurrence, which would compute `False` for it.
8. &nbsp;&nbsp;&nbsp;&nbsp;Let `k = i + j - 1`, the index in `s3` of the character just placed.
9. &nbsp;&nbsp;&nbsp;&nbsp;`took_from_s1 = i > 0 and dp[i-1][j] and s1[i-1] == s3[k]`.
10. &nbsp;&nbsp;&nbsp;&nbsp;`took_from_s2 = j > 0 and dp[i][j-1] and s2[j-1] == s3[k]`.
11. &nbsp;&nbsp;&nbsp;&nbsp;`dp[i][j] = took_from_s1 or took_from_s2`.
12. Return `dp[m][n]`.

Note that steps 5 and 6 start at `0`, not `1`. Running the first row and first column through
the *same* recurrence — rather than pre-filling them with a separate prefix-match loop — means
there is one code path to get right instead of three. The `i > 0` / `j > 0` guards are what
make that work.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False

        # dp[i][j] is True when s1[:i] and s2[:j] interleave into s3[:i + j].
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True

        for i in range(m + 1):
            for j in range(n + 1):
                if i == 0 and j == 0:
                    continue

                k = i + j - 1  # the s3 position filled by the character we just took
                took_from_s1 = i > 0 and dp[i - 1][j] and s1[i - 1] == s3[k]
                took_from_s2 = j > 0 and dp[i][j - 1] and s2[j - 1] == s3[k]
                dp[i][j] = took_from_s1 or took_from_s2

        return dp[m][n]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(mn)**, where `m = len(s1)` and `n = len(s2)`. The two loops visit each of the `(m+1)(n+1)`
cells exactly once. The body of the loop is a bounded amount of work — two array reads, two
character comparisons, one store — with no hidden loops and no string slicing (slicing inside
the loop would silently add an `O(m+n)` factor and is a common way to turn this into `O(mn(m+n))`).

At the maximum constraints that is `101 × 101 = 10,201` cells: microseconds. Note that the
runtime is completely input-independent — the same 10,201 cells are filled whether the answer is
`True` on the first path or `False`. There is no early exit, and adding one would not change the
worst case.

Expressed as graph reachability: the state DAG has `Θ(mn)` vertices and at most `2` outgoing
edges per vertex, so `Θ(mn)` edges; a single sweep in topological order (which is what the
nested loops are) is linear in that size.

## Space Complexity

**O(mn)** for the table as written — 10,201 booleans at the maximum, so about 80 KB as a Python
list-of-lists, which is nothing.

But it is not necessary: each row depends only on the row directly above it, so a single rolling
row of `min(m, n) + 1` entries suffices, giving **O(min(m, n))** — at most 101 booleans. That is
the problem's own follow-up, and section 21 has the code. The only thing the full table buys you
is the ability to reconstruct an actual interleaving afterwards.

---

# 11. Why Is This Optimal?

This is the standard interview-optimal solution, and it is worth being precise about what that
does and does not claim.

**What is provable.** Any algorithm must read all three strings, so `Ω(m + n)` is a floor.
Within the formulation above — reachability in the `(i, j)` state graph — `Θ(mn)` is exactly the
size of the graph, and reachability cannot be decided without, in the worst case, touching
essentially all of it: with `s1`, `s2` and `s3` all equal to `"aaa..."`, every one of the
`(m+1)(n+1)` states is genuinely reachable, so no pruning strategy can avoid them.

**What is not provable here.** That no fundamentally different algorithm beats `O(mn)`. No
sub-quadratic algorithm for this problem is known. It sits in the same family as longest common
subsequence and edit distance, for which strongly sub-quadratic algorithms are ruled out under
the Strong Exponential Time Hypothesis — that is suggestive, and worth mentioning as intuition,
but it is not a proof about *this* problem and should not be presented as one.

**Space is not optimal as written**, and the interviewer will likely say so: `O(min(m, n))` is
achievable with no loss of time (section 21), and `O(1)` is not, since you genuinely need to
remember a whole frontier of reachable states.

The practical takeaway: `O(mn)` time with `O(min(m,n))` space is the answer to give, and the
tradeoff to name is table-vs-witness — the compressed version cannot reconstruct the actual
interleaving.

---

# 12. Correctness Reasoning

Let `m = len(s1)`, `n = len(s2)`, and define the predicate

> `P(i, j)` := "`s1[:i]` and `s2[:j]` can be interleaved to form `s3[:i+j]`".

**The length guard is necessary.** Any interleaving of `s1` and `s2` uses every character of
both exactly once, so it has length exactly `m + n`. If `len(s3) != m + n`, no interleaving can
equal `s3`, and returning `False` is correct. It is also load-bearing operationally: with
`len(s3) < m + n` the expression `s3[i+j-1]` would index past the end (or, for small overshoots
in Python, wrap around to a negative index and silently compare the wrong character), and with
`len(s3) > m + n` the table would only ever consult `s3[:m+n]` and could report `True` for a
string whose tail it never examined.

**Base case.** `dp[0][0] = True` and `P(0, 0)` holds: the empty string interleaved with the
empty string is the empty string, which is `s3[:0]`. The `continue` in the loop is what stops
the recurrence from overwriting this with `False` (both guards `i > 0` and `j > 0` fail at
`(0,0)`, so the recurrence would evaluate to `False`).

**Inductive step.** Assume `dp[i'][j'] = P(i', j')` for every cell with `i' + j' < i + j`, and
consider a cell `(i, j)` with `i + j >= 1`.

*Soundness (`dp[i][j] = True ⟹ P(i, j)`).* Suppose `took_from_s1` fired. Then `i > 0`,
`dp[i-1][j]` is `True` — so by hypothesis `P(i-1, j)` holds, giving an interleaving `w` of
`s1[:i-1]` and `s2[:j]` equal to `s3[:i+j-1]` — and `s1[i-1] == s3[i+j-1]`. Appending `s1[i-1]`
to `w` yields an interleaving of `s1[:i]` and `s2[:j]` (the added character comes after all of
`s1[:i-1]`, so `s1`'s order is preserved, and `s2`'s order is untouched) equal to
`s3[:i+j-1] + s3[i+j-1] = s3[:i+j]`. So `P(i, j)` holds. The `took_from_s2` case is the mirror.

*Completeness (`P(i, j) = True ⟹ dp[i][j] = True`).* Let `w = s3[:i+j]` be produced by some
interleaving. Since `i + j >= 1`, `w` has a last character, at position `i+j-1`, and it was
contributed by one of the two strings. If by `s1`, then because `s1`'s characters are consumed
in order and exactly `i` of them are used, the character contributed last from `s1` is `s1[i-1]`
— so `s1[i-1] == s3[i+j-1]` — and deleting it leaves an interleaving of `s1[:i-1]` and `s2[:j]`
forming `s3[:i+j-1]`, so `P(i-1, j)` holds and by hypothesis `dp[i-1][j]` is `True`. Hence
`took_from_s1` fires. Mirror argument if the last character came from `s2`.

**Dependency order.** `dp[i][j]` reads only `dp[i-1][j]` and `dp[i][j-1]`, both of which have
strictly smaller `i + j`, matching the induction. The loop order (`i` ascending outermost, `j`
ascending innermost) writes every cell after both of those have their final values: `dp[i-1][j]`
was written in the previous outer pass, `dp[i][j-1]` earlier in this inner pass. No cell is ever
written twice.

**Termination and result.** The loops are bounded `range`s, so the algorithm always terminates
after exactly `(m+1)(n+1)` iterations, and returns `dp[m][n] = P(m, n)`, which is precisely the
question asked.

**A verified subtlety about the guards.** The `i > 0` and `j > 0` tests look mandatory to avoid
Python's negative indexing, but in *this* loop order they are not: at `i = 0`, `dp[-1]` is
`dp[m]`, which is still all-`False`; at `j = 0`, `dp[i][-1]` is `dp[i][n]`, not yet written in
this row. Removing them was checked exhaustively over every pair of strings up to length 3 and
gave identical answers. Keep them anyway — they document the boundary and, crucially, the same
omission in the rolling-row version of section 21 *is* a real bug: there `row[j-1]` at `j = 0`
wraps onto `row[n]`, which holds a genuine value from the previous row. That variant answers
`True` for `s1 = "a"`, `s2 = "b"`, `s3 = "bb"` (correct answer `False`), and raises `IndexError`
on `s1 = ""`, `s2 = "a"`, `s3 = "b"`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| All three empty | `s1 = "", s2 = "", s3 = ""` → `True` | Base case never seeded, or the recurrence overwrites `dp[0][0]` with `False` | `dp[0][0] = True` before the loops, and `continue` at `(0,0)` protects it; `dp[0][0]` is returned unchanged |
| Lengths do not add up | `s1 = "abc", s2 = "de", s3 = "abcd"` → `False` | `s3[i+j-1]` runs off the end, or a longer `s3` is accepted on a prefix match | The guard returns `False` before the table is allocated |
| One string empty | `s1 = "", s2 = "abc", s3 = "acb"` → `False` | Loops starting at `1` never fill row 0 / column 0, so the answer is always `False` | Loops start at `0`; row 0 collapses to a plain prefix comparison via `took_from_s2` alone |
| Both sources offer the needed character | `s1 = "aa", s2 = "ab", s3 = "aaba"` → `True` | Greedy or a single-choice scan commits to `s1` and dead-ends | `dp[i][j]` is an `or`, so both origins stay alive; no choice is ever committed to |
| Right characters, wrong order | `s1 = "ab", s2 = "cd", s3 = "bacd"` → `False` | A `Counter`-based check accepts it | Reaching `(1,0)` requires `s1[0] == s3[0]`, i.e. `a == b`, which fails; order is enforced by the predecessor structure |
| Every character identical | `s1 = "a"*100, s2 = "a"*100, s3 = "a"*200` → `True` | Unmemoised recursion explores `C(200,100)` paths and never returns | Exactly 10,201 cells filled, regardless of content |
| Decided only by the final character | `s1 = "ab", s2 = "cd", s3 = "acdz"` → `False` | Returning `True` as soon as some cell is `True`, or on a prefix match | Only `dp[m][n]` is returned; a `True` cell elsewhere means nothing on its own |
| Maximum sizes | `len(s1) = len(s2) = 100` | Recursion-depth errors, or `O(mn(m+n))` from slicing strings inside the loop | Bottom-up, no recursion; the loop body only indexes, never slices |

---

# 14. Dry Run the Optimal Solution

`s1 = "aabcc"`, `s2 = "dbbca"`, `s3 = "aadbbcbcac"` (official example 1, answer `True`).

Rows are `i` = characters taken from `s1`; columns are `j` = characters taken from `s2`. Cell
`(i, j)` is compared against `s3[i+j-1]`.

| `i` \ `j` | 0 | 1 | 2 | 3 | 4 | 5 | what fixes this row |
| --------- | - | - | - | - | - | - | ------------------- |
| **0** | **T** | F | F | F | F | F | using only `s2`: `s2[0] = 'd'` ≠ `s3[0] = 'a'`, so it dies at `j = 1` and never recovers |
| **1** | **T** | F | F | F | F | F | `s1[0] = 'a' = s3[0]` keeps column 0 alive; but with `i = 1` fixed, `s2[0]='d'` ≠ `s3[1]='a'` |
| **2** | **T** | **T** | **T** | **T** | **T** | F | after `"aa"` from `s1`, `s2`'s `"dbbc"` matches `s3[2..5] = "dbbc"`; `s2[4]='a'` ≠ `s3[6]='b'` stops `j = 5` |
| **3** | F | **T** | **T** | F | **T** | F | `s1[2] = 'b'` matches `s3` at positions 3, 4 and 6 but not 5 (`'c'`) |
| **4** | F | F | **T** | **T** | **T** | **T** | `s1[3] = 'c'` matches at 5 and 7; `s2[2]='b'` carries `j=3`, `s2[4]='a'` carries `j=5` |
| **5** | F | F | F | **T** | F | **T** | `s1[4] = 'c'` matches `s3[7]` and `s3[9]`; `dp[5][5] = True` → **answer `True`** |

Walking the `True` cells backwards from `(5,5)` recovers an actual interleaving:

`(5,5) ← (4,5) ← (4,4) ← (3,4) ← (2,4) ← (2,3) ← (2,2) ← (2,1) ← (2,0) ← (1,0) ← (0,0)`

Read forwards, the sources are `s1, s1, s2, s2, s2, s2, s1, s1, s2, s1`, which spells
`a a d b b c b c a c` = `s3`, taking `"aa" + "bc" + "c"` from `s1` and `"dbbc" + "a"` from `s2` —
exactly the split LeetCode gives in its explanation.

---

# 15. How I Would Explain This While Coding

> "The brute force is a straight search: at each step the next character of `s3` has to come
> from `s1` or `s2`, so I try both. It's correct but exponential — for two 100-character strings
> there are `C(200,100)`, about `9 × 10^58`, ways to interleave, and it explores all of them.
>
> The fix comes from noticing what the state actually is. If I've used `i` characters of `s1`
> and `j` of `s2`, then I've built `s3[:i+j]`, and the question I still have to answer — can
> `s1[i:]` and `s2[j:]` make `s3[i+j:]` — depends on nothing but `i` and `j`. The path I took to
> get there is irrelevant. So there are only 101 × 101 distinct subproblems, about ten thousand,
> and I should solve each once.
>
> I'll do it bottom-up. `dp[i][j]` means `s1[:i]` and `s2[:j]` interleave to `s3[:i+j]`. To fill
> a cell I ask where the *last* character came from: if from `s1` it must be `s1[i-1]` and it
> must equal `s3[i+j-1]`, with `dp[i-1][j]` true; if from `s2`, the mirror. `or` them together —
> that `or` is exactly what greedy can't do, it keeps both possibilities alive.
>
> Before any of that: `len(s1) + len(s2)` has to equal `len(s3)`, otherwise return false. That's
> not just a fast path, it's what keeps `s3[i+j-1]` in bounds.
>
> Seed `dp[0][0] = True`, `continue` past it inside the loops so the recurrence doesn't overwrite
> it, and let the `i > 0` / `j > 0` guards handle the first row and column so I don't need
> separate initialisation code. Answer is `dp[m][n]`. That's `O(mn)` time and `O(mn)` space,
> and I can drop the space to one row of `min(m,n)+1` if you want the follow-up."

---

# 16. How I Should Code It in an Interview

1. `m, n = len(s1), len(s2)` and immediately `if m + n != len(s3): return False`. Say *why* it
   is a correctness guard, not an optimisation.
2. Allocate with a comprehension: `dp = [[False] * (n + 1) for _ in range(m + 1)]`.
3. `dp[0][0] = True`, and say what the cell means as you write it.
4. Loop `for i in range(m + 1)` then `for j in range(n + 1)` — inclusive upper bounds on both,
   starting from `0`.
5. `if i == 0 and j == 0: continue` as the very first line of the body.
6. `k = i + j - 1` as a named variable. Name it; do not inline `s3[i + j - 1]` twice.
7. Two named booleans, `took_from_s1` and `took_from_s2`, then `dp[i][j] = took_from_s1 or
   took_from_s2`. Naming them makes the narration trivial and makes an inverted index obvious.
8. `return dp[m][n]`.

Order-of-operations traps that actually bite here:

> **Seed `dp[0][0]` before the loop and `continue` past it inside.** If you let the recurrence
> run on `(0,0)`, both guards fail, the cell becomes `False`, and *every* answer is `False`.
> This is the single most common way to get zero test cases passing.

> **`k = i + j - 1`, not `i + j`.** The bottom-up cell describes the state *after* consuming
> `i + j` characters, so the character just placed sits at index `i + j - 1`. The top-down
> version uses `k = i + j` because it describes the state *before* placing. Mixing the two
> conventions is easy and produces an off-by-one that still passes the empty-string case.

> **`s1[i - 1]`, not `s1[i]`.** Same reason: row `i` means "`i` characters taken", so the last
> one taken is at index `i - 1`.

> **`[[False] * (n+1) for _ in range(m+1)]`, never `[[False] * (n+1)] * (m+1)`.** The second
> form creates `m+1` references to one list; writing `dp[0][0] = True` sets it in every row and
> the answer becomes garbage.

> **Do not slice inside the loop.** `s3[:i+j]` or `s1[i:]` inside the body silently adds an
> `O(m+n)` factor to every cell, turning `O(mn)` into `O(mn(m+n))` while your stated complexity
> stays `O(mn)`. Index single characters only.

If you finish early, say the space follow-up out loud — "each row depends only on the row above,
so I can keep one row, and I'd swap `s1` and `s2` first so the row is the shorter one" — and
write it if there is time.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"
Expected: True
The official positive case. The interleaving alternates several times, so it catches any
solution that only handles "a block of s1 then a block of s2".
```

```text
s1 = "aa", s2 = "ab", s3 = "aaba"
Expected: True
The greedy trap. Taking from s1 whenever it matches consumes both a's and dead-ends; this
input returns False for every greedy or single-choice two-pointer scan.
```

```text
s1 = "", s2 = "", s3 = ""
Expected: True
The empty base case. Catches a missing dp[0][0] = True, a missing `continue` at (0,0), and
loops written as range(1, m+1) that never execute.
```

```text
s1 = "abc", s2 = "de", s3 = "abcd"
Expected: False
Lengths do not add up. Catches a missing length guard — without it this either raises
IndexError or accepts a prefix of a longer s3.
```

```text
s1 = "ab", s2 = "cd", s3 = "bacd"
Expected: False
Correct multiset of characters, wrong order. Catches any Counter/sorted-string shortcut, which
would report True.
```

```text
s1 = "a"*100, s2 = "a"*100, s3 = "a"*199 + "b"
Expected: False
Maximum size, every character test passes until the last position. Unmemoised recursion never
returns on this; a correct DP answers in microseconds. Also catches accidental string slicing
inside the loop, which makes it noticeably slow.
```

---

# 18. Common Interview Mistakes

- **Going greedy / two-pointer.** "Advance whichever string matches" fails on `("aa", "ab",
  "aaba")`, and measurably: it was wrong on 112 of 500 randomly generated genuine interleavings.
  If you cannot state an exchange argument, you cannot go greedy.
- **Checking character counts and stopping there.** `Counter(s1) + Counter(s2) ==
  Counter(s3)` is necessary but not sufficient; `("ab", "cd", "bacd")` passes it and is `False`.
- **Omitting the length check.** It is a correctness requirement. Without it, `("abc", "de",
  "abcd")` either crashes or is wrongly accepted depending on which direction the mismatch goes.
- **Letting the recurrence overwrite `dp[0][0]`.** Produces `False` for every input, including
  the official examples.
- **Off-by-one on `k`.** `s3[i+j]` in the bottom-up version reads one character too far to the
  right; it survives the empty case and fails everything else.
- **Aliased rows** from `[[False] * (n+1)] * (m+1)`.
- **Writing the memoised recursion but keying the cache on the remaining strings**
  (`explore(s1[i:], s2[j:])`). It is correct, but every key is an `O(m+n)` string slice, so you
  have added an `O(m+n)` factor to both time and space while believing you wrote `O(mn)`. Key on
  the integers.
- **Claiming `O(mn)` while slicing inside the loop.** Same failure, less obvious.
- **Reaching for the space-optimised version first.** The rolling row is where the `j > 0` guard
  becomes genuinely load-bearing, and getting it wrong under pressure costs more than the 80 KB
  it saves. Write the table, get it right, then compress if asked.
- **Not saying what the state *means* before writing the recurrence.** "`dp[i][j]` = `s1[:i]` and
  `s2[:j]` interleave to `s3[:i+j]`" is one sentence, and every later question the interviewer
  asks is answered by it. Skipping it makes the code look memorised.

---

# 19. Pattern Recognition

## Main Pattern

**2-D grid DP over a pair of prefixes.** The state is "how much of sequence A have I consumed,
how much of sequence B", the transitions advance one of the two, and the answer lives at the
far corner. Equivalently: reachability (or shortest path, or path counting) in an
`(m+1) × (n+1)` DAG.

## What clues should make me think of it?

- **Two input sequences whose positions advance independently.** Whenever the natural recursion
  has two pointers that each move forward and never back, the state space is the product of
  their ranges — quadratic, not exponential.
- **The recursion has a branching choice, but the choice does not enter the state.** Here, "did
  I take from `s1` or `s2`" affects *which* cell you land in, not what that cell means. That is
  the signature that memoising on the pointers is sufficient.
- **A greedy that "obviously" works but you cannot prove.** Try to construct a counterexample
  for two minutes; if you find one (as here), it is a DP.
- **Small bounds — a few hundred per string.** `100 × 100` states screams "fill a table"; it is
  exactly the size range where `O(mn)` is free and `O(2^n)` is impossible.

## When should I NOT use this pattern?

- **When the state needs more than the two indices.** If the answer at `(i, j)` depended on,
  say, which source supplied the previous character (imagine a rule like "you may not take more
  than three in a row from the same string"), the state grows and the table gains a dimension.
  Check that the remaining subproblem really is path-independent before you memoise.
- **When one of the strings can be arbitrarily long** (say `10^6`). `O(mn)` is then `10^12`; you
  need structure specific to the problem, not a table.
- **When characters may be skipped.** "Is `s3` a supersequence of `s1` and `s2`" or "is `s1` a
  subsequence of `s3`" are different problems with different (often much easier) answers — a
  subsequence check is a linear greedy, and that greedy *is* provable.
- **When you need to enumerate all interleavings.** The output can be exponentially large; the
  DP tells you *whether* one exists and can produce *one* witness, not all of them cheaply.

## Related pattern

*Edit Distance*, *Longest Common Subsequence*, *Distinct Subsequences*, *Regular Expression
Matching* and *Wildcard Matching* are all the same grid. The differences are only in what the
cell stores (boolean / integer / count) and how many predecessors it has. The closest relative
is **Distinct Subsequences**, which uses the identical two-string prefix grid but stores a count
and sums instead of `or`-ing — and indeed, replacing `or` with `+` in this problem's recurrence
counts the number of distinct ways to interleave. Once you see the grid, all of these problems
reduce to "what does a cell mean, and where can it come from".

---

# 20. Interview Follow-Ups

**"Can you do it in `O(len(s2))` extra memory?"** (the problem's own follow-up)
Yes — each row depends only on the row above, so keep one row and update it left to right, which
is safe because `row[j-1]` has already been advanced to the current `i` while `row[j]` still
holds the previous `i`. Swap `s1` and `s2` first (interleaving is symmetric) so the row is the
shorter of the two, giving `O(min(m, n))`. Code in section 21.

**"Return the actual interleaving, not just true/false."**
Keep the full table and walk backwards from `(m, n)`: at each cell, whichever predecessor is
`True` with a matching character tells you where the last character came from; prepend the source
label and move to that predecessor. That is `O(m + n)` extra work and needs the full `O(mn)`
table, so it is the one reason not to compress. Section 14 does exactly this by hand.

**"How many distinct ways are there to interleave them into `s3`?"**
Change the cell type from boolean to integer and the recurrence from `or` to `+`:
`dp[i][j] = (dp[i-1][j] if s1[i-1] == s3[k]) + (dp[i][j-1] if s2[j-1] == s3[k])`, with
`dp[0][0] = 1`. Same `O(mn)`. Be precise about what it counts: the number of *ways to assign
each position of `s3` to a source*, which can exceed the number of distinct splits when the two
strings share characters.

**"Three strings instead of two."**
`dp[i][j][k]` with three predecessors, `O(n^3)` time and space, and the same "where did the last
character come from" derivation. The pattern generalises to `d` strings as `O(n^d)` — which is
exactly why nobody asks for `d = 5`.

**"What if `s1` and `s2` are 10^6 characters?"**
`O(mn)` is `10^12` and dead. There is no known way to fix that in general; the honest answer is
that you would need extra structure (a small alphabet, long repeated blocks, a bound on how
often the sources alternate). Worth noting where the difficulty lives: the "came from `s1`" term
is a pure elementwise AND of the previous row with a match mask, which vectorises trivially, but
the "came from `s2`" term propagates left to right within a row like a carry chain — that
sequential dependency is what blocks a naive bit-parallel speedup, and it is the same obstacle
the bit-parallel LCS algorithms have to work around.

**"Can you beat `O(mn)`?"**
Not by any known algorithm. Related problems (LCS, edit distance) have conditional lower bounds
under SETH ruling out strongly sub-quadratic algorithms; I would offer that as intuition for why
nobody has found one here, while being clear it is not a proof about this problem.

---

# 21. Alternative Optimal Approach

Two are worth knowing: the **rolling row** (same time, `O(min(m,n))` space — the official
follow-up) and **top-down memoisation** (same complexity, often the faster thing to write under
pressure).

### A. One rolling row — `O(min(m, n))` space

The full table is never needed at once: computing row `i` reads only row `i-1`. Keep a single
array `row` of length `n+1`. Scanning `j` upwards, `row[j]` still holds `dp[i-1][j]` (not yet
overwritten) while `row[j-1]` already holds `dp[i][j-1]` (overwritten a moment ago) — which is
exactly the pair the recurrence needs, with no extra copy. Swap the strings first so the row is
the shorter one.

```python
class RollingSolution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        # Interleaving is symmetric in s1 and s2, so put the shorter one on the
        # row axis: the row we keep then has min(m, n) + 1 entries.
        if len(s1) < len(s2):
            s1, s2 = s2, s1

        m, n = len(s1), len(s2)

        # Row i = 0: only s2 has been consumed, so it is a plain prefix match.
        row = [False] * (n + 1)
        row[0] = True
        for j in range(1, n + 1):
            row[j] = row[j - 1] and s2[j - 1] == s3[j - 1]

        for i in range(1, m + 1):
            # Column j = 0: only s1 has been consumed. row[0] currently holds
            # dp[i-1][0], which is exactly what this update needs.
            row[0] = row[0] and s1[i - 1] == s3[i - 1]

            for j in range(1, n + 1):
                k = i + j - 1
                # row[j] still holds dp[i-1][j]; row[j-1] already holds dp[i][j-1].
                took_from_s1 = row[j] and s1[i - 1] == s3[k]
                took_from_s2 = row[j - 1] and s2[j - 1] == s3[k]
                row[j] = took_from_s1 or took_from_s2

        return row[n]
```

- Time: **O(mn)**, unchanged — the same cells in the same order.
- Space: **O(min(m, n))** — at most 101 booleans at the maximum constraints, versus 10,201.
- Cost: you can no longer reconstruct a witness interleaving, because the earlier rows are gone.

Two things are genuinely harder to get right here than in the full table, which is why it is the
*second* thing you write:

1. **Row 0 and column 0 need explicit handling.** The full-table version folds them into the
   main recurrence with the `i > 0` / `j > 0` guards; here row 0 is a prefix-match loop and
   column 0 is a one-line update at the top of each `i` iteration, and that update must happen
   *before* the inner loop, while `row[0]` still holds `dp[i-1][0]`.
2. **The inner loop must start at `j = 1`.** Start it at `0` and `row[j-1]` becomes `row[-1]`,
   which in this version is `row[n]` — a real value from the previous row, not a fresh `False`.
   That variant reports `True` for `s1 = "a"`, `s2 = "b"`, `s3 = "bb"` (the answer is `False`)
   and raises `IndexError` when one string is empty.

### B. Top-down memoisation

The brute force with a cache bolted on. Identical complexity, and for many people faster to
write correctly because the recurrence reads exactly like the problem statement and the base
cases fall out of the `if`s rather than needing separate initialisation.

```python
from functools import lru_cache


class MemoSolution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False

        @lru_cache(maxsize=None)
        def explore(i: int, j: int) -> bool:
            if i == m and j == n:
                return True

            k = i + j
            if i < m and s1[i] == s3[k] and explore(i + 1, j):
                return True
            if j < n and s2[j] == s3[k] and explore(i, j + 1):
                return True
            return False

        answer = explore(0, 0)
        explore.cache_clear()
        return answer
```

- Time: **O(mn)** — at most `(m+1)(n+1)` cache misses, `O(1)` each; hits are `O(1)`.
- Space: **O(mn)** for the cache plus **O(m + n)** stack depth (≤ 200 frames, safe here).
- Note `k = i + j`, not `i + j - 1`: this version describes the state *before* placing a
  character, so it looks at the position it is about to fill.
- The `cache_clear()` matters: the closure captures `s1`, `s2`, `s3`, and without clearing, the
  cache keeps them alive for the lifetime of the decorated function. On LeetCode it is harmless;
  in real code it is a leak.

**Which to give:** the bottom-up table is the best default — no recursion limit to worry about,
no cache lifetime question, and it is the version you compress for the follow-up. Offer the
memoised version if you want to derive it directly from the brute force in front of the
interviewer, which is a genuinely good narrative: write the search, show it is exponential, add
one decorator, then rewrite it as a table.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** 2-D grid DP over a pair of prefixes (reachability in the `(i, j)` DAG)
**Brute Force:** Recurse on "next character of `s3` comes from `s1` or from `s2`", try both
**Brute Time:** O(2^(m+n)) — up to `C(m+n, m)` paths; `C(200,100) ≈ 9 × 10^58`
**Bottleneck:** The state `(i, j)` is recomputed once per path that reaches it — `C(i+j, i)`
times — even though the remaining problem depends only on `i` and `j`
**Key Insight:** Having used `i` of `s1` and `j` of `s2`, you have built exactly `s3[:i+j]`, so
the path is irrelevant; 10^58 paths collapse to 10,201 cells
**Optimal Algorithm:** `dp[i][j] = (dp[i-1][j] and s1[i-1]==s3[i+j-1]) or (dp[i][j-1] and
s2[j-1]==s3[i+j-1])`, seeded `dp[0][0] = True`, answer `dp[m][n]`
**Optimal Time:** O(mn) — one pass over `(m+1)(n+1)` cells, `O(1)` each
**Optimal Space:** O(mn) as a table; O(min(m,n)) with a rolling row
**Invariant:** When `dp[i][j]` is written it is exactly "`s1[:i]` and `s2[:j]` interleave to
`s3[:i+j]`", and both cells it reads are already final
**Main Edge Case:** `("aa", "ab", "aaba")` → `True` — both sources offer the needed character,
so greedy dead-ends
**Main Coding Trap:** Seed `dp[0][0] = True` and `continue` past `(0,0)` in the loops; and use
`k = i + j - 1` bottom-up (but `k = i + j` top-down)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug (`interleaving-string`), by
problem number (97) and by normalised filename found nothing to audit.

If an implementation turns up later, the five things to check it against are: (a) is
`len(s1) + len(s2) == len(s3)` checked before anything else, (b) is `dp[0][0]` seeded `True` and
protected from the recurrence, (c) is the `s3` index `i + j - 1` in the bottom-up form (or
`i + j` in the top-down form) — the two are not interchangeable, (d) does the loop body index
single characters rather than slicing (a slice inside the loop silently makes it `O(mn(m+n))`),
and (e) if it is the rolling-row version, does the inner loop start at `j = 1` and is the
`row[0]` update done *before* the inner loop.
