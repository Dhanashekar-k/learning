# Combinations

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/combinations
**Topics:** Backtracking, Recursion, Combinatorics
**Main Pattern:** Backtracking over a subset tree with a `start` index (symmetry breaking) plus a feasibility bound
**CSV Position:** 159
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given two integers `n` and `k`, produce **every** way of choosing `k` distinct numbers from
`1, 2, …, n`. Each choice is a *combination*: order inside it does not matter, so `[1, 2]` and
`[2, 1]` are the same thing and must appear only once.

Details that matter:

- The universe is `1..n`, **1-indexed**, not `0..n-1`. Off-by-one in the range is the single
  most common way to fail this problem's first test.
- Combinations, not permutations. `C(n, k)` results, not `P(n, k)`.
- The results may come back in any order, and the numbers inside each result may too — but
  emitting them in increasing order is both natural and free, and it is how you avoid
  duplicates in the first place.
- Constraints: `1 <= n <= 20`, `1 <= k <= n`. So `k` is never zero and never exceeds `n`; a
  valid answer always exists and is never empty.

What makes this different from most problems: **there is no cleverness to find, because the
output *is* the work.** The answer has `C(n, k)` entries of `k` numbers each — for the maximum
case `n = 20, k = 10` that is `184756 × 10 = 1,847,560` integers. No algorithm can produce that
in less time than it takes to write it down. So the entire game is: *generate exactly the
things you need, and nothing else.* Every wasted candidate is pure loss.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "all `k`-element subsets of `{1..n}`", and say explicitly that order inside a
   subset is irrelevant so `[1,2]` and `[2,1]` collapse to one answer.
2. Say the output size out loud: `C(n, k)`, up to `184756` at these constraints. That
   immediately frames the complexity target as *output-sensitive*.
3. Give the tiny example by hand — `n = 4, k = 2` has six answers — and point out that
   listing them in increasing-first order is the easy way to be sure you have them all.
4. Name the baseline (enumerate all `2^n` subsets, keep the ones of size `k`) and the measured
   waste, then move to backtracking.

Something you could actually say:

> "So I need every `k`-sized subset of the numbers 1 through `n`, one entry per subset, and
> `[1,2]` and `[2,1]` count as the same subset. There are `C(n,k)` of them — at `n=20, k=10`
> that's about 185 thousand lists — so no algorithm can be faster than writing that output out.
> The naive version is to enumerate all `2^n` bitmasks and keep the ones with exactly `k` bits.
> That works at `n=20` but it builds a million subsets to keep 185 thousand, and if `k` were 20
> it'd build a million to keep one. What I want instead is a search that only ever walks down
> branches that can still finish, so I'll do DFS where each level picks the next number and
> every pick must be strictly larger than the previous one."

---

# 3. Clarifying Questions

- Does the order of the combinations in the output list matter? (No — "may be returned in any
  order". Worth confirming, because it changes whether you can be tested by exact list
  equality.)
- Does the order of numbers *within* one combination matter? (No, but I will emit them
  increasing — that is what makes duplicate elimination free.)
- Is the range `1..n` or `0..n-1`? (`1..n`.)
- Can `k` be `0`, or larger than `n`? (The constraints say `1 <= k <= n`, but it is worth
  asking what you should return for `k = 0` — mathematically it is `[[]]`, one empty
  combination, and a good implementation should not crash there.)
- Should I return a fully materialised list, or would a generator be acceptable? (LeetCode
  wants a list; in real code a lazy generator is usually better.)

**Which constraints decide the algorithm:** `n <= 20` is small enough that even the
`2^n = 1,048,576` powerset enumeration completes. That is unusual — normally the brute force
is off the table on size alone — so here the argument against it is *waste ratio*, not
wall-clock. `2^n / C(n, k)` is `5.68` at `k = 10`, about `52,429` at `k = 1`, and `1,048,576`
at `k = 20`. `n <= 20` also caps recursion depth at 20, so there is no stack-depth risk and no
reason to reach for an explicit stack.

---

# 4. What Should I Notice?

### "Combinations" — the word itself is the algorithmic instruction

`[1,2]` and `[2,1]` are the same answer, so a naive "pick any unused number at each of `k`
levels" search would produce every subset `k!` times. The standard fix is **symmetry
breaking**: impose a canonical order on each answer and generate only the canonical form. Here
the canonical form is "strictly increasing", which is enforced by a single parameter — a
`start` index that says *the smallest number I am still allowed to take*. After picking `num`,
recurse with `start = num + 1`. That one line is the difference between `C(n,k)` and `P(n,k)`
work, and between a correct answer and one full of duplicates.

### "Return all possible …"

The word **all** means this is an *enumeration* problem. There is no optimisation, no counting
formula, no DP to exploit — you must materialise every answer. That fixes the shape of the
solution (DFS with an explicit partial answer that you push to and pop from) and it fixes the
complexity target (`Θ(size of output)`). If a problem says "how many combinations", that is a
completely different problem solved with `math.comb` in `O(1)`.

### `k` is fixed and equal to the recursion depth

Every answer has exactly `k` elements, so the recursion tree has uniform depth `k` and the base
case is a length check, not a value check. That is much simpler than *Subsets* (where every
node is an answer) or *Combination Sum* (where the base case is a running total).

### `C(n, k)` can be far smaller than `2^n` — so pruning is not cosmetic

This is the observation that makes the difference between a mediocre and a strong answer. If I
have already picked `t` numbers and the smallest number I may still take is `start`, then the
values available to me are `{start, …, n}` — exactly `n - start + 1` of them — and I need
`k - t` more. If `n - start + 1 < k - t`, this branch **cannot possibly** produce an answer,
and every bit of work under it is wasted. Cutting those branches off is one arithmetic
comparison, and section 6 shows it removes 99.87 % of the search tree at `n = 20, k = 18`.

### `n <= 20` and `k <= n`

Small enough that recursion depth is never a problem, and small enough that Python's function
call overhead — not the algorithm — is the dominant cost. Worth knowing if you are asked to
make it fast in practice rather than in `O()`.

---

# 5. Brute-Force Approach

## Intuition

Every subset of `{1..n}` corresponds to one `n`-bit mask: bit `v-1` set means value `v` is in
the subset. So enumerate all `2^n` masks, count the set bits, and keep the masks with exactly
`k`. No recursion, no cleverness, obviously correct.

## Algorithm

1. For `mask` from `0` to `2^n - 1`:
2. &nbsp;&nbsp;If the number of set bits in `mask` is not `k`, skip it.
3. &nbsp;&nbsp;Otherwise build the list of values `v` in `1..n` whose bit is set, in increasing
   order.
4. &nbsp;&nbsp;Append that list to the result.
5. Return the result.

## Python Code

```python
from typing import List


class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        result = []

        # Every subset of {1..n} is one bitmask; keep the ones of size exactly k.
        for mask in range(1 << n):
            if bin(mask).count("1") != k:
                continue
            combination = [value for value in range(1, n + 1) if mask & (1 << (value - 1))]
            result.append(combination)

        return result
```

Note this emits combinations in numeric mask order, which for `n = 4, k = 2` is
`[1,2], [1,3], [2,3], [1,4], [2,4], [3,4]` — a different order from the sample output but
equally accepted, since the problem allows any order.

## Time Complexity

The outer loop runs `2^n` times. `bin(mask).count("1")` builds an `n`-character string and
scans it, so it is `O(n)`, and it runs for *every* mask including the rejected ones. The list
comprehension is another `O(n)` but only for the `C(n,k)` accepted masks. Total:
**`O(2^n · n)`**. At `n = 20` that is about `2 × 10^7` cheap operations — a couple of seconds
in Python, which actually passes, but only just.

## Space Complexity

**`O(n)`** auxiliary — the temporary string from `bin()` and the list being built. The
`O(k · C(n,k))` result list is output, not auxiliary space.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is **subsets of the wrong size**. We construct and inspect all `2^n` masks
but keep only `C(n, k)`. The exact overhead ratio is `2^n / C(n, k)`:

| `n = 20`, `k` = | 1 | 2 | 10 | 18 | 20 |
| --------------- | -: | -: | -: | -: | -: |
| masks examined | 1,048,576 | 1,048,576 | 1,048,576 | 1,048,576 | 1,048,576 |
| masks kept | 20 | 190 | 184,756 | 190 | 1 |
| wasted factor | 52,429× | 5,519× | 5.7× | 5,519× | 1,048,576× |

Even in the best case (`k = n/2`, where the binomial coefficient is largest) we do almost six
times more work than the output requires, and for extreme `k` we do five orders of magnitude
more. The deeper problem is that the enumeration has **no memory**: it re-examines mask
`0b1111…` from scratch even though it already knows that masks with too many bits are useless.
There is no way to "skip ahead" past a family of doomed masks, because the loop is a flat
counter with no structure to exploit.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of waste, and it is worth separating them because they have different fixes.

**Waste 1 — building things you throw away.** `2^n - C(n,k)` of the masks are rejected. Every
one of them cost an `O(n)` popcount. Nothing about a rejected mask is remembered, so the same
"too many bits set" conclusion is re-derived a million times over.

**Waste 2 — no incremental structure.** A combination is built one element at a time in the
real world, but the bitmask loop rebuilds each candidate from scratch. If mask `A` and mask `B`
share their low 15 bits, the loop still re-examines those 15 bits twice. There is a tree
hiding here — "have I taken 1? have I taken 2? …" — and the flat loop flattens it away.

## What information do I wish I had?

Two wishes, and they lead to the same construction:

> "I wish I could build each combination **incrementally**, so that the prefix `[1, 3]` is
> constructed once and then shared by every answer that starts with `[1, 3]`."

> "And once I have a partial combination, I wish I could tell in `O(1)` whether it is even
> *possible* to finish it — so I never descend into a branch that has already run out of
> numbers."

## What data structure or technique provides that?

**Depth-first backtracking over a decision tree**, with two pieces of state:

- `path` — the numbers picked so far, shared and mutated in place (append before recursing,
  pop after). This grants wish 1: a prefix is built once, and every answer beneath it reuses it.
- `start` — the smallest number still allowed. Recursing with `start = num + 1` after picking
  `num` forces every path to be strictly increasing, which is the symmetry breaking that makes
  each subset appear exactly once. No `visited` set, no `sorted()`, no de-duplication pass.

And the **feasibility bound** grants wish 2. Let me derive it rather than quote it, because
getting it right by reasoning is the whole point:

- Let `still_needed = k - len(path)` be how many more numbers I must pick.
- The numbers I may still pick are `start, start+1, …, n`. There are `n - start + 1` of them.
- Since every pick must be strictly larger than the last, I can use each candidate at most
  once, so I can finish **iff** `n - start + 1 >= still_needed`.
- Rearranged: `start <= n - still_needed + 1`.

So the loop should run `for num in range(start, highest_start + 1)` with
`highest_start = n - still_needed + 1`. Two sanity checks on the formula:

- `still_needed == 1` gives `highest_start = n`. Right — with one number left to pick, `n`
  itself is a legal choice.
- `n = 4, k = 2`, empty path gives `still_needed = 2` and `highest_start = 3`. Right — starting
  a pair at `4` leaves nothing above it.

Without the bound, the loop runs to `n` and the doomed branches are caught only later, at the
bottom, by producing no output.

## What complexity does that remove?

Symmetry breaking removes the `k!` duplicate factor: `n^k` naive sequences (or `P(n,k)` with a
`visited` set) collapse to `C(n,k)` paths. That is the big win, and it also removes the need
for any de-duplication data structure.

The feasibility bound removes the dead branches. Measured node counts for the two versions
(same code, bound removed):

| `n`, `k` | nodes with bound | nodes without bound | leaves (`C(n,k)`) |
| -------- | ---------------: | ------------------: | ----------------: |
| 20, 2  | 210 | 211 | 190 |
| 20, 10 | 352,716 | 616,666 | 184,756 |
| 20, 18 | 1,330 | 1,048,555 | 190 |
| 20, 20 | 21 | 1,048,576 | 1 |

Read that table honestly: when `k` is small the bound does essentially nothing (210 vs 211),
because with few picks left almost every start value is still viable. When `k` approaches `n`
it is transformative — `1,330` nodes instead of over a million, a 788× cut, and at `k = n` it
turns the entire powerset walk into a single straight line of 21 nodes. And at the "hardest"
middle case `k = 10` it still removes 43 % of the nodes.

The end result is an algorithm whose node count is bounded by `(k+1) · C(n,k)`: with the bound
in place **every node has at least one leaf below it**, and each leaf has exactly `k` ancestors.
So the total work is proportional to the size of the output, which is the best any algorithm
can do.

---

# 7. Optimal Approach

## Core Idea

Walk a decision tree of depth `k`. At each node you hold a strictly increasing partial
combination `path` and the smallest number you are still allowed to take, `start`. If `path`
already has `k` numbers, snapshot it into the result and return. Otherwise try every legal next
number `num` from `start` up to the feasibility bound: append it, recurse from `num + 1`, then
pop it and try the next.

## Why This Works

Two properties do all the work:

- **Strictly increasing paths ⟺ subsets, one-to-one.** Any `k`-subset has exactly one
  increasing arrangement, and the recursion generates exactly the increasing arrangements. So
  every answer is produced, and no answer is produced twice — with no de-duplication anywhere.
- **The bound never cuts a real answer.** Suppose the answer `s_1 < s_2 < … < s_k` is being
  built and we have already placed `s_1 … s_t`. Then `still_needed = k - t` and
  `start = s_t + 1`. Because `s_{t+1} < s_{t+2} < … < s_k <= n` are `k - t` distinct values
  starting at `s_{t+1}`, we must have `s_{t+1} <= n - (k - t - 1) = n - still_needed + 1`,
  which is exactly `highest_start`. So `s_{t+1}` is inside the loop range and the answer is
  reached. The bound only removes branches that provably contain nothing.

## Invariant

**At every entry into `backtrack(start)`, `path` holds a strictly increasing sequence of values
from `1..n`, every value in it is strictly less than `start`, and `len(path) < k` unless we are
at a leaf — and at that leaf `path` is a complete valid combination that has never been emitted
before.**

Two consequences worth stating:

- Because every element of `path` is `< start`, the loop `range(start, …)` can never re-pick a
  value already in `path`. That is why no `visited` set is needed and why duplicates are
  impossible.
- `path` is a single mutable list reused across the whole search, so the result must store a
  **copy** (`path[:]`). Appending `path` itself would append a reference that later `pop()`
  calls mutate, and the final answer would be `C(n,k)` copies of the same (eventually empty)
  list — a bug that looks bizarre and is very common.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty `result` list and an empty `path` list.
2. Define `backtrack(start)`:
3. &nbsp;&nbsp;If `len(path) == k`, append a **copy** of `path` to `result` and return.
4. &nbsp;&nbsp;Compute `still_needed = k - len(path)`.
5. &nbsp;&nbsp;Compute `highest_start = n - still_needed + 1`.
6. &nbsp;&nbsp;For `num` from `start` to `highest_start` inclusive:
7. &nbsp;&nbsp;&nbsp;&nbsp;Append `num` to `path`.
8. &nbsp;&nbsp;&nbsp;&nbsp;Call `backtrack(num + 1)` — `num + 1`, never `start + 1` and never
   `num`.
9. &nbsp;&nbsp;&nbsp;&nbsp;Pop the last element of `path` (undo the choice).
10. Call `backtrack(1)` — the universe starts at 1, not 0.
11. Return `result`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        result = []
        path = []

        def backtrack(start: int) -> None:
            if len(path) == k:
                result.append(path[:])  # copy: `path` keeps mutating after this
                return

            still_needed = k - len(path)
            # If we pick `num` now, the values num+1..n must supply still_needed - 1
            # more, so we need n - num >= still_needed - 1.
            highest_start = n - still_needed + 1
            for num in range(start, highest_start + 1):
                path.append(num)
                backtrack(num + 1)
                path.pop()

        backtrack(1)
        return result
```

---

# 10. Optimal Complexity

## Time Complexity

**`Θ(k · C(n, k))`.**

Derivation. The tree has exactly `C(n, k)` leaves — one per combination, by the one-to-one
correspondence in section 7. Because of the feasibility bound, every internal node has at least
one leaf beneath it, and every leaf sits at depth `k`, so each leaf "pays for" at most `k`
ancestors. The number of nodes is therefore at most `k · C(n,k) + 1`. The measured counts in
section 6 confirm this comfortably (`352,716` nodes against a bound of `10 × 184,756`).

Work per node is `O(1)` amortised — an append, a pop, an integer comparison — except at a leaf,
where copying `path` costs `O(k)`. Total: `O(k · C(n,k))` for the copies plus `O(k · C(n,k))`
for the traversal, i.e. `Θ(k · C(n,k))`.

For the maximum case `n = 20, k = 10` that is about `1.85 × 10^6` integer writes, which runs in
well under a second.

## Space Complexity

**`O(k)` auxiliary.** `path` never exceeds `k` entries and the recursion never goes deeper than
`k` frames, and `k <= n <= 20`. Nothing else is allocated per node.

The **output** is `Θ(k · C(n,k))` integers — about 1.85 million at maximum constraints — but
that is the required answer, not auxiliary space, and no implementation can avoid it while
still returning a list.

---

# 11. Why Is This Optimal?

Yes, and this is one of the rare problems where the claim is airtight rather than hand-wavy.

The function must **return** a list containing `C(n, k)` lists of `k` integers each. Simply
writing that structure into memory takes `Θ(k · C(n,k))` time, so **every** correct algorithm —
including any yet to be invented — has that as a lower bound. Our algorithm runs in
`Θ(k · C(n,k))`. It matches the lower bound, so it is optimal up to constant factors. This is
called *output-sensitive optimality*, and it is the right way to talk about enumeration
problems.

The only remaining room is constant factors and auxiliary space:

- Auxiliary space `O(k)` is also optimal — you need somewhere to hold the combination you are
  currently building.
- If the caller could consume results lazily (a generator), peak memory drops from
  `Θ(k · C(n,k))` to `O(k)`, but total time is unchanged. LeetCode's signature forces the list.
- Python function-call overhead is the real constant here; the iterative version in section 21
  is measurably faster without changing the asymptotics.

---

# 12. Correctness Reasoning

**Everything emitted is valid.** A snapshot is taken only when `len(path) == k`. Every value
appended came from `range(start, …)` with `start >= 1` and `highest_start <= n`, so all values
lie in `[1, n]`. And because each recursive call raises `start` to `num + 1`, values along a
path strictly increase, so they are distinct and sorted.

**Nothing valid is missed.** Let `S = {s_1 < s_2 < … < s_k}` be any `k`-subset. Consider the
path that picks `s_1, s_2, …, s_k` in order. Each pick is legal: at step `t+1` we have
`start = s_t + 1 <= s_{t+1}` (so `s_{t+1}` is at or after the loop's lower bound), and the
argument in section 7 shows `s_{t+1} <= highest_start` (so it is at or before the upper bound).
Therefore the loop at that node does visit `s_{t+1}` and the path is followed to depth `k`,
where `S` is emitted.

**Nothing is emitted twice.** Two different leaves correspond to two different strictly
increasing sequences, and a set has exactly one strictly increasing arrangement, so distinct
leaves are distinct subsets.

**The copy is necessary and sufficient.** `result.append(path[:])` takes a snapshot; subsequent
`path.pop()` calls cannot affect it. Without the slice, all entries would alias one list.

**Termination.** `start` strictly increases on every recursive call and the loop is empty once
`start > highest_start <= n`, so no branch can descend more than `k` levels.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Smallest legal input | `n = 1, k = 1` → `[[1]]` | Starting the search at `0`, giving `[[0]]`; or an empty result from an off-by-one in `highest_start` | `backtrack(1)`; `still_needed = 1`, `highest_start = 1`, so the loop is exactly `range(1, 2)` |
| `k == n` | `n = 5, k = 5` → `[[1,2,3,4,5]]` | Emitting many partial answers, or the bound cutting the only real answer | At depth `t` the bound gives `highest_start = t + 1`, so exactly one value is legal at each level — a single straight path |
| `k == 1` | `n = 4, k = 1` → `[[1],[2],[3],[4]]` | Recursing when no recursion is needed; forgetting that a length-1 list is still a list | `highest_start = n`, so the root loop covers all of `1..n` and each child is immediately a leaf |
| `k == n - 1` | `n = 4, k = 3` → 4 answers | An `n - k` vs `n - k + 1` slip in the bound, which drops `[2,3,4]` | Root bound is `n - k + 1 = 2`, so both `1` and `2` are tried as first elements |
| Result aliasing | any `n, k` | `result.append(path)` returns `C(n,k)` copies of the same list — all empty at the end | `path[:]` snapshots the current contents |
| Duplicate combinations | `n = 4, k = 2` must have 6 entries, not 12 | Recursing with `start` (or `1`) instead of `num + 1`, producing `[1,2]` and `[2,1]` | `backtrack(num + 1)` forces strict increase |
| `k == 0` (outside the stated constraints) | `n = 3, k = 0` → `[[]]` | A crash, or an infinite loop, or returning `[]` | The length check fires immediately at the root and emits one empty combination |
| Maximum output | `n = 20, k = 10` → 184,756 entries | An `O(2^n)` powerset approach that also allocates a million discarded lists | Node count stays proportional to the output; auxiliary memory stays `O(k)` |

---

# 14. Dry Run the Optimal Solution

`n = 4`, `k = 2`. `path` starts empty; `backtrack(1)` is the root.

| step | call | `path` on entry | `still_needed` | `highest_start` | loop range | action |
| ---- | ---- | --------------- | -------------: | --------------: | ---------- | ------ |
| 1 | `backtrack(1)` | `[]` | 2 | `4-2+1 = 3` | `1..3` | try `num = 1` (note: `4` is **pruned** — a pair cannot start at 4) |
| 2 | `backtrack(2)` | `[1]` | 1 | `4-1+1 = 4` | `2..4` | try `num = 2` |
| 3 | leaf | `[1,2]` | — | — | — | emit `[1,2]`, pop → `[1]` |
| 4 | (same call) | `[1]` | 1 | 4 | `2..4` | `num = 3` → emit `[1,3]`; `num = 4` → emit `[1,4]`; pop → `[]` |
| 5 | `backtrack(3)` | `[2]` | 1 | 4 | `3..4` | `num = 3` → emit `[2,3]`; `num = 4` → emit `[2,4]`; pop → `[]` |
| 6 | `backtrack(4)` | `[3]` | 1 | 4 | `4..4` | `num = 4` → emit `[3,4]`; pop → `[]` |
| 7 | root loop ends | `[]` | — | — | — | return `[[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]]` |

Two things to point at while narrating. First, at the root the loop stops at `3`: the bound has
already removed the `num = 4` branch, which would have entered `backtrack(5)` with one number
still needed and no numbers left. Second, the output order is exactly lexicographic, and it
matches `itertools.combinations(range(1, 5), 2)` element for element — a fact worth knowing,
because it lets you check your implementation against the standard library in one line.

---

# 15. How I Would Explain This While Coding

> "I'll do DFS where the state is the partial combination and the smallest number I'm still
> allowed to take. At each node, if the partial combination already has `k` numbers I snapshot
> it — a copy, because I'm mutating the same list all the way down — and return. Otherwise I
> loop over the candidate numbers. Two things about that loop. The lower bound is `start`, and
> after picking `num` I recurse with `num + 1`, which is what forces every combination to be
> increasing and is why I never generate `[2,1]` as well as `[1,2]`. The upper bound is the
> pruning: I need `k - len(path)` more numbers, and after picking `num` only `n - num` numbers
> remain above it, so I need `n - num >= still_needed - 1`, which means `num` can go up to
> `n - still_needed + 1`. Without that bound I'd walk into branches that can never finish —
> at `n = 20, k = 18` that's the difference between about 1,300 nodes and about a million. Then
> append, recurse, pop. Total time is proportional to the output size, `k` times `C(n,k)`, which
> is the best possible since I have to write that output down anyway."

---

# 16. How I Should Code It in an Interview

1. Set up `result` and `path` in the enclosing function, and use a **closure** rather than
   passing them as parameters. It keeps the recursive signature down to one argument and makes
   the state obvious.
2. Write the base case first: `if len(path) == k: result.append(path[:]); return`. Say the word
   "copy" out loud as you type the slice.
3. Compute `still_needed` and `highest_start` as **named variables** on their own lines. Do not
   inline `n - k + len(path) + 1` into the `range` — it is correct but unreadable, and if you
   get a sign wrong you will not be able to see it.
4. Loop, append, recurse with `num + 1`, pop. Three lines, always in that order.
5. Kick off with `backtrack(1)`.

Order-of-operations traps that actually bite here:

> **Recurse with `num + 1`, not `start + 1` and not `num`.** `start + 1` advances the window by
> one regardless of what you actually picked, which lets you re-pick values and produces
> nonsense. `num` (no increment) allows repeats, turning this into *Combinations with
> Repetition* — a different problem with a different answer count.

> **Copy at the base case, not at the append site of `path`.** `result.append(path)` stores a
> reference to the single shared list. Every subsequent `pop()` mutates it, and the returned
> answer is `C(n,k)` aliases of one empty list. It is a silent, total failure and it looks
> nothing like an off-by-one, so it is worth pre-empting with the slice.

> **Pop unconditionally after the recursive call.** If you `return` early out of the loop, or
> put the `pop()` inside an `if`, the path is left dirty for the next sibling branch. Keeping
> append/recurse/pop as an unbroken three-line block is the discipline that prevents this.

> **The universe is 1-indexed.** `backtrack(1)` and `range(start, highest_start + 1)`. Starting
> at `0` fails `n = 1, k = 1` immediately.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 4, k = 2
Expected: [[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]]   (6 entries, any order)
The official case. Catches recursing with `start + 1` or `num` instead of `num + 1` (which
gives duplicates or repeats), and catches an inclusive/exclusive slip in the loop range.
```

```text
n = 1, k = 1
Expected: [[1]]
The minimum input. Catches starting the search at 0, and catches a highest_start formula that
is one too small (which would return []).
```

```text
n = 4, k = 3
Expected: [[1,2,3],[1,2,4],[1,3,4],[2,3,4]]   (4 entries)
The k == n-1 case, which is where an over-aggressive pruning bound shows up: an `n - k`
instead of `n - k + 1` at the root drops [2,3,4] and returns only 3 entries.
```

```text
n = 5, k = 5
Expected: [[1,2,3,4,5]]   (exactly 1 entry)
k == n. Catches a bound that cuts the single valid path, and catches emitting partial paths.
```

```text
n = 20, k = 10
Expected: len(result) == 184756, first == [1..10], last == [11..20]
Scale plus ordering. Confirms the count matches C(20,10) exactly (so no duplicates and no
missing entries) and that the recursion has no aliasing bug — with aliasing, every entry
would be identical.
```

```text
Compare against itertools.combinations(range(1, n+1), k) for every n in 1..12, k in 1..n
Expected: exact list equality, element for element
The backtracking order is lexicographic, which is exactly what itertools produces, so this is
a free exhaustive oracle. Catches any missing or extra combination in one shot.
```

---

# 18. Common Interview Mistakes

- **Recursing with `start + 1` instead of `num + 1`.** The loop variable is what you picked;
  `start` is only where the loop began. This produces wrong output while looking plausible.
- **Appending `path` instead of `path[:]`.** The classic backtracking aliasing bug. Everything
  in the result mutates together and you end up with a list of empty lists.
- **Forgetting the `pop()`**, or putting it inside a conditional. The next sibling branch then
  starts with a dirty prefix.
- **Using a `visited` set or an `if num not in path` check.** Both are unnecessary — the
  `start` parameter already guarantees no repeats — and `num not in path` is an `O(k)` scan
  that quietly inflates the complexity.
- **Generating permutations and de-duplicating with a set of sorted tuples.** It gives the right
  answer at `k!` times the cost and shows you did not see the symmetry-breaking idea.
- **Claiming the pruning "makes it `O(C(n,k))`" and stopping there.** It does not remove the
  `k` factor — copying each answer costs `k`. Be precise: `Θ(k · C(n,k))`.
- **Overstating the pruning.** It is a big win when `k` is close to `n` and nearly nothing when
  `k` is small (210 nodes versus 211 at `n=20, k=2`). Say which regime it helps in; that is a
  far better answer than "pruning makes it fast".
- **Hard-coding `0`-based numbering** and returning `[[0,1]]` for `n = 2, k = 2`.
- **Reaching for `itertools.combinations` as the answer.** Fine as a sanity check or a
  one-liner in production, but the interviewer is asking you to write the search.

---

# 19. Pattern Recognition

## Main Pattern

**Backtracking over a subset tree with a `start` index for symmetry breaking, plus a
feasibility bound on the loop's upper limit.**

## What clues should make me think of it?

- The output is **all** of something — "return all combinations / subsets / partitions /
  arrangements". Enumeration, not optimisation.
- The results are **sets, not sequences**: `[1,2]` and `[2,1]` are the same. That is the tell
  for a `start` index. If order *did* matter, you would need a `visited` array instead, and the
  answer count would be `P(n,k)` rather than `C(n,k)`.
- Each answer is built by a sequence of independent **choices**, and a partial answer can be
  extended or abandoned. That is exactly append / recurse / pop.
- The answer count is much smaller than the naive search space — the signal that pruning is
  worth deriving rather than skipping.

## When should I NOT use this pattern?

- When the question asks **how many**, not **which ones**. `C(n,k)` is `math.comb(n, k)` in
  `O(k)`; enumerating 184,756 lists to take `len()` of them is absurd.
- When you need **one** valid answer rather than all of them — a greedy or a direct
  construction usually exists, and backtracking is overkill.
- When the output would be astronomically large. Backtracking is only viable because the
  output is viable; at `n = 60, k = 30` the answer has `10^17` entries and no algorithm helps.
- When elements may **repeat in the input** and you need distinct results — you then need the
  extra "skip equal siblings at the same depth" rule from *Subsets II* / *Combination Sum II*,
  and a bare `start` index is not enough.

## Related pattern

*Subsets* (problem 30 in this list) is the same tree with the base case removed — every node is
an answer instead of only the depth-`k` ones. *Permutations* (problem 49) is the same skeleton
with the `start` index replaced by a `used` array, which is precisely the change that stops
breaking symmetry and takes you from `C(n,k)` to `n!`. *Combination Sum* keeps the `start`
index but makes the base case a running total and allows re-picking the same index. Learning
these four as one family — "what is the base case, and what stops repeats?" — is much more
efficient than learning them separately.

---

# 20. Interview Follow-Ups

**"What if numbers could be reused — `[1,1]` is allowed?"**
Recurse with `backtrack(num)` instead of `backtrack(num + 1)`. That is the only change to the
recursion, though the feasibility bound has to go (with repeats, any `start <= n` can finish).
The answer count becomes `C(n + k - 1, k)`.

**"Can you return a generator instead of a list?"**
Replace `result.append(path[:])` with `yield path[:]` and the recursive call with
`yield from backtrack(num + 1)`. Peak memory drops from `Θ(k·C(n,k))` to `O(k)`. Total time is
unchanged — you have moved the cost to the consumer, not removed it. This is usually the right
call in production code and is a good thing to volunteer.

**"Write it without recursion."**
See section 21 — the iterative next-combination "odometer".

**"Give me the `i`-th combination in lexicographic order without generating the others."**
That is *combinatorial unranking*. Walk the positions left to right; at each position, for each
candidate value, `C(remaining values, remaining picks)` tells you how many combinations start
with that prefix. Skip forward while `i` exceeds that count. `O(n·k)` time, `O(k)` space, and it
handles `i` up to `C(n,k)` without ever materialising the list.

**"What if the input is an arbitrary array with duplicate values?"**
Sort it first, then at each recursion level skip a candidate if it equals the previous candidate
*at the same depth* (`if j > start and arr[j] == arr[j-1]: continue`). The `start` index alone
does not prevent duplicate *results* when the values themselves repeat.

**"Do it with bit manipulation."**
Gosper's hack computes the next integer with the same popcount in a few operations:
`c = x & -x; r = x + c; x = (((r ^ x) >> 2) // c) | r`. Start from `(1 << k) - 1` and iterate
while the value is below `1 << n`. It enumerates exactly the `C(n,k)` valid masks with no
wasted candidates — asymptotically the same as backtracking, and a nice thing to mention,
though decoding each mask to a list still costs `O(k)` (or `O(n)` if done naively).

---

# 21. Alternative Optimal Approach

**Iterative "odometer" — repeatedly transform one combination into the next.**

Start from the lexicographically first combination, `[1, 2, …, k]`. To advance:

- Position `i` (0-based) can hold at most `n - k + 1 + i`, because the `k - 1 - i` positions to
  its right must hold strictly larger values that still fit inside `n`. (Check it: the last
  position, `i = k-1`, caps at `n`; the first caps at `n - k + 1`. Both are right.)
- Scan from the right for the first position not yet at its cap. If there is none, the last
  combination has been emitted and we are done.
- Increment that position, then reset everything to its right to the smallest legal values —
  consecutive integers counting up from it.

```python
from typing import List


class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        result = []
        combination = list(range(1, k + 1))  # lexicographically first: [1, 2, ..., k]

        while True:
            result.append(combination[:])

            # Position i is capped at n - k + 1 + i, because the k - 1 - i positions
            # to its right must hold larger values and still fit inside n.  Find the
            # rightmost position that has not hit its cap.
            i = k - 1
            while i >= 0 and combination[i] == n - k + 1 + i:
                i -= 1
            if i < 0:
                return result

            combination[i] += 1
            for j in range(i + 1, k):
                combination[j] = combination[j - 1] + 1
```

- Time: `Θ(k · C(n,k))` — same as backtracking. Each output costs `O(k)` to copy; the scan and
  reset are `O(k)` worst case and `O(1)` amortised, since most steps only touch the last
  position.
- Space: `O(k)` auxiliary, and **no recursion at all** — which matters if `k` could be large
  enough to blow Python's default 1000-frame limit (it cannot here, since `k <= 20`).
- Output order: identical to the backtracking version and to `itertools.combinations`, verified
  by exact list equality for every `n` up to 12 and for `n = 20, k = 10`.

Why the backtracking version is still the better interview answer: the cap formula
`n - k + 1 + i` is easy to derive wrong under pressure and impossible to debug by staring at
it, whereas the recursive version's correctness is visible line by line. Learn the iterative
one because it is how `itertools.combinations` actually works and because "can you do it
without recursion?" is a standard follow-up.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Backtracking on a depth-`k` subset tree; `start` index breaks the
permutation symmetry, feasibility bound trims dead branches
**Brute Force:** Enumerate all `2^n` bitmasks, keep the ones with popcount `k`
**Brute Time:** `O(2^n · n)` — about `2 × 10^7` at `n = 20`
**Bottleneck:** Builds `2^n` candidates to keep `C(n,k)`; the waste ratio is `2^n / C(n,k)`,
which is `5.7×` at `k = 10` and over `10^6×` at `k = 20`
**Key Insight:** Generate only strictly increasing sequences (one per subset, so no
de-duplication is ever needed), and stop a branch the moment `n - start + 1 < k - len(path)`
**Optimal Algorithm:** `backtrack(start)`; emit `path[:]` at depth `k`; else loop
`num` from `start` to `n - (k - len(path)) + 1`, append / recurse on `num + 1` / pop
**Optimal Time:** `Θ(k · C(n,k))` — matches the output size, so genuinely optimal
**Optimal Space:** `O(k)` auxiliary (output is `Θ(k · C(n,k))`)
**Invariant:** `path` is strictly increasing, every value in it is `< start`, so no value can
ever be re-picked
**Main Edge Case:** `k == n` — the bound must leave exactly one legal value per level, not zero
**Main Coding Trap:** `result.append(path[:])` — a bare `path` aliases one list; and recurse on
`num + 1`, never `start + 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files; there is no source tree, so no prior
implementation of this problem exists to compare against. A search by title, by the LeetCode
slug `combinations`, and by normalised filename found nothing.

If code appears here later, the four things to check are: (a) the result stores `path[:]` and
not `path`; (b) the recursive call passes `num + 1`, not `start + 1` or `num`; (c) the loop's
upper bound is `n - (k - len(path)) + 1` inclusive — the `+ 1` is what keeps `k == n - 1` and
`k == n` working; and (d) the search starts at `1`, matching the problem's 1-indexed universe.
The fastest way to check all four at once is exact list comparison against
`[list(c) for c in itertools.combinations(range(1, n + 1), k)]` over every `n` and `k` up to 12,
since the backtracking order is lexicographic.
