# Random Pick with Weight

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/random-pick-with-weight
**Topics:** Array, Math, Binary Search, Prefix Sum, Randomized
**Main Pattern:** Prefix sums + binary search (inverse-CDF sampling)
**CSV Position:** 142
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

This is a **design** problem, not a single-function problem. We build a class from an array `w`
of positive integer weights. Then `pickIndex()` is called many times, and each call must return
an index `i` in `[0, len(w) - 1]` with probability **exactly** `w[i] / sum(w)`, independently of
previous calls.

Details that actually matter:

- **Two operations with separate budgets.** The constructor runs once; `pickIndex` runs up to
  `10^4` times. Work you can push into the constructor is effectively free; work inside
  `pickIndex` is paid for repeatedly. Getting that split right *is* the problem.
- **"The probability of picking index `i` is `w[i] / sum(w)`"** is a hard requirement, not a
  vibe. An answer that is approximately proportional, or that is proportional except at
  boundaries, is wrong.
- **Weights are positive** (`1 <= w[i] <= 10^5`), so no index has zero probability and every
  index must be reachable — including the one with weight 1 sitting next to one with weight
  100,000.
- **The sum can be huge**: `10^4` weights of `10^5` each gives `sum(w) = 10^9`. That single
  number kills the most obvious implementation.
- **Constraints:** `1 <= len(w) <= 10^4`, `1 <= w[i] <= 10^5`, at most `10^4` calls to
  `pickIndex`.

What makes it hard is not the algorithm — it is that **you cannot see a wrong answer**. A
function returning a valid index every time can still have the wrong distribution, and a single
run tells you nothing. The bugs live in interval boundaries (`<` versus `<=`) and in mismatched
conventions between how you draw the random number and how you search for it, both of which
produce output that looks perfectly plausible.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Name what is being asked in standard terms: sampling from a discrete distribution given by
   unnormalised weights.
2. Give the physical picture — laying the weights end to end and throwing a dart — because the
   whole solution falls out of it.
3. State the naive design and price it against `sum(w)`.
4. Say what you will measure separately: build cost versus per-pick cost.

Something you could actually say:

> "So I need to sample an index proportionally to its weight, and I'll be called up to ten
> thousand times, so I want the per-call work small and I'm happy to precompute in the
> constructor. The picture I have is a number line: I lay down a segment of length `w[0]`, then
> one of length `w[1]`, and so on, filling `[0, total)`. Throwing a uniform dart at that line
> hits segment `i` with probability exactly `w[i]/total`, because that's how long the segment
> is. The naive way to implement it is to literally expand the array — put index `i` into a
> list `w[i]` times and pick a random element — but the total weight can be `10^9`, so that
> list doesn't fit in memory. The fix is to store only the segment boundaries, which is the
> prefix-sum array, and then 'which segment did the dart hit' is a predecessor search on a
> sorted array — binary search, `O(log n)` per pick."

---

# 3. Clarifying Questions

- **Can the weights change after construction?** If updates are possible, prefix sums are the
  wrong structure (every update rewrites a suffix) and I would use a Fenwick tree instead.
- **How many picks relative to `n`?** Here it is `10^4` picks against `10^4` weights, which
  makes an `O(n)`-per-pick scan cost the same as `n²` overall — worth saying before choosing.
- **Do you want exact rational probabilities, or is a floating-point draw acceptable?** A
  `random.random()` draw is uniform over `2^53` values; if you want probabilities that are
  exactly rational I would draw an integer with `randrange` instead and flip the binary-search
  convention to match.
- **May I assume the RNG is available and is not a bottleneck?** And should it be seedable, so
  the behaviour is reproducible in tests?
- **Must `pickIndex` be thread-safe / re-entrant?** The structure is read-only after
  construction, so it already is, but it is worth confirming that no shared mutable state is
  expected.
- **Should consecutive calls be independent?** I will assume yes (no "sample without
  replacement" semantics), since the statement describes each call in isolation.

**Which constraints actually decide the algorithm:** `sum(w)` up to `10^9` is the constraint
that eliminates the expansion approach outright — not "too slow" but *impossible*: a Python
list of `10^9` integers needs roughly 8 GB of pointers alone. `10^4` picks against `10^4`
weights is what eliminates a linear scan per pick: `10^8` interpreted steps is minutes, while
`10^4 × log₂(10^4) ≈ 1.4 × 10^5` steps is instant. Finally, `sum(w) ≤ 10^9 < 2^53` is what makes
floating-point arithmetic safe here — every prefix value is exactly representable as a double,
so no rounding creeps into the comparisons.

---

# 4. What Should I Notice?

### "probability of picking index `i` is `w[i] / sum(w)`"

That is the definition of sampling from a discrete distribution whose probability mass function
is `w` normalised. The textbook method is **inverse-CDF sampling**: build the cumulative
distribution, draw a uniform value, and return the first point where the cumulative function
exceeds it. Recognising the standard name is worth saying, but the interval picture below is
what you should actually reason with.

### The weights are integers, so think of them as *lengths*

Lay segment `i` of length `w[i]` on the number line, end to end, starting at 0. Index `i` then
owns the interval `[prefix[i-1], prefix[i])`, and the whole line `[0, total)` is covered exactly
once. A uniform point on `[0, total)` lands in segment `i` with probability
`length(i) / total = w[i] / total`, which is precisely the requirement. The problem has become
geometry, and the geometry is trivially correct.

### "Which segment contains this point?" is a predecessor search

The boundaries are `prefix[0] < prefix[1] < … < prefix[n-1]` — **strictly** increasing, because
every weight is at least 1. A strictly increasing array is a sorted array, and finding where a
value falls in a sorted array is binary search. That is the entire optimisation: `O(n)` scan
becomes `O(log n)` search *because the prefix array is inherently sorted*, with no sorting step
required.

### It is a design problem: heavy build, light query

The constructor is called once and can afford `O(n)` or even `O(n log n)`; `pickIndex` is called
`10^4` times and should be sublinear. Whenever a problem gives you a class with one
initialisation and many queries, the first question is always "what can I precompute?" — same
instinct as LRU Cache or a prefix-sum range-query structure.

### `sum(w)` can be `10^9`

Any approach whose memory or build time scales with the *total weight* rather than with the
*number of weights* is dead on arrival. The prefix array replaces a run of `w[i]` identical
entries with a single boundary — a run-length encoding of the naive pool, compressing `10^9`
entries into `10^4`.

### Randomised output means you cannot test by inspection

Two consequences worth stating out loud in an interview. First, the correctness argument must
be made *on paper* (section 12), because no example can demonstrate it. Second, when you write
tests, they have to be either deterministic tests of the *mapping* (script the random draw) or
statistical tests of the *distribution* (chi-square over many trials). Section 17 does both.

---

# 5. Brute-Force Approach

## Intuition

Since a weight is an integer, take the definition completely literally: if index 3 has weight 5,
put five copies of the number 3 into a bag. Then every element of the bag is equally likely, and
index `i` appears `w[i]` times out of `total`, so drawing one uniformly gives exactly
`w[i] / total`. Build the bag in the constructor, and `pickIndex` is a single uniform draw from
a list.

This is the naive *design*, and it is the right baseline for a design problem: it has the
correct behaviour and the wrong resource profile.

## Algorithm

1. In the constructor, create an empty list `pool`.
2. For each index `i`, append `i` to `pool` exactly `w[i]` times.
3. `pickIndex` returns `pool[randrange(len(pool))]`.

## Python Code

```python
import random
from typing import List


class Solution:

    def __init__(self, w: List[int]):
        self.pool = []
        for index, weight in enumerate(w):
            self.pool.extend([index] * weight)

    def pickIndex(self) -> int:
        return self.pool[random.randrange(len(self.pool))]
```

## Time Complexity

Let `S = sum(w)` and `n = len(w)`.

- **Constructor: O(n + S).** Each of the `S` slots is written once; the loop overhead adds `n`.
  With `S = 10^9` this is on the order of a minute in CPython even before memory pressure.
- **`pickIndex`: O(1).** One RNG call and one list index — genuinely constant, which is why this
  approach is worth knowing: it has the *best possible* query time.

## Space Complexity

**O(S)** — one list entry per unit of weight. At the maximum, `10^9` entries. A CPython list of
`10^9` elements needs about 8 GB for the pointer array alone, before the integer objects. This
is not a constant-factor problem; it is a category error.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is **redundancy inside each run**. The pool stores `w[i]` copies of the same
value `i`, and all those copies carry a single fact: "the range of positions from `prefix[i-1]`
to `prefix[i]` belongs to index `i`." That fact is two numbers, not `w[i]` numbers. The
representation is therefore inflated by exactly the weight — a factor of up to `10^5` here.

Note what is *not* wrong with it: the probability logic is perfect, and the query is O(1). When
`sum(w)` is small (say a few thousand), this is a completely reasonable implementation and you
should say so rather than dismissing it. What kills it here is only the size of `S`.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**In space, inside the constructor.** The pool is a sequence of runs: `w[0]` copies of 0, then
`w[1]` copies of 1, and so on. Storing a run of identical values explicitly is the textbook
case for **run-length encoding** — keep the boundaries, drop the repetition. The boundaries of
these runs are exactly the cumulative sums `w[0]`, `w[0]+w[1]`, …, i.e. the prefix-sum array.
That one observation takes the memory from `O(S)` to `O(n)`: from `10^9` down to `10^4`.

But compressing the pool costs us the thing that made `pickIndex` O(1): we can no longer index
straight into position `t` of the pool, because the pool no longer exists. We only have the run
boundaries, and we must work out *which run position `t` falls into*. So the natural first
version after compression is:

```
target = random.random() * total
for index, bound in enumerate(prefix):
    if target < bound:
        return index
```

**In time, across calls.** That linear scan is where the second repetition lives. The prefix
array is built once and never changes, yet every one of the `10^4` calls walks it from the start
again, re-deriving the same ordering facts. With `n = 10^4` and `10^4` calls that is `10^8`
comparisons — the same total work as the `O(n²)` algorithm we would refuse to write for an array
problem. And the scan systematically ignores something we already know about the data.

## What information do I wish I had?

> "I have a uniform point `t` in `[0, total)` and a list of segment boundaries. I wish I could
> jump directly to the segment containing `t`, in far fewer than `n` steps."

The wish is answerable because of a property we get for free: since every `w[i] ≥ 1`, the prefix
array is **strictly increasing**. It is sorted, by construction, with no sorting step. A linear
scan over a sorted array is the canonical thing binary search replaces.

Phrase the query precisely, because the phrasing determines the tie-breaking rule:
*find the first index whose prefix boundary is **strictly greater** than `t`.* That is exactly
`bisect_right`.

## What data structure or technique provides that?

**Prefix sums built once in the constructor + `bisect_right` per pick.**

- `prefix[i] = w[0] + … + w[i]`, computed with a running total in one pass — not with
  `sum(w[:i+1])` per element, which would be `O(n²)`.
- `total = prefix[-1]`, stored rather than recomputed.
- `pickIndex` draws `target = random.random() * total`, uniform on `[0, total)`, and returns
  `bisect_right(prefix, target)`.

The half-open convention is not a detail, it is the correctness argument. Index `i` owns
`[prefix[i-1], prefix[i])` — closed on the left, open on the right — so the intervals tile
`[0, total)` with no gaps and no overlaps, and `bisect_right` is precisely the function that
maps a point to the owner of its half-open interval. Section 12 does this properly.

The draw and the search must be paired. `random.random() * total` (continuous, `[0, total)`)
pairs with `bisect_right`. An integer draw `randrange(1, total + 1)` (discrete, `1..total`)
pairs with `bisect_left`. **Mixing them is a real bug, not a stylistic wobble**: with
`w = [1, 3]` and an integer target from `{1,2,3,4}`, `bisect_right` returns `[1, 1, 1, 2]` —
index 0 is never picked at all, and target `4` returns index 2, which is out of range for a
two-element array.

## What complexity does that remove?

- **Space: O(S) → O(n).** From up to `10^9` entries to at most `10^4`. This is the change that
  makes the problem solvable at all.
- **Constructor time: O(n + S) → O(n).** One pass over the weights.
- **Per-pick time: O(n) → O(log n).** Each `bisect` step halves the candidate range, so
  `⌈log₂(10^4)⌉ = 14` comparisons replace up to `10^4`. Across the full `10^4` calls, `10^8`
  comparisons become about `1.4 × 10^5`.

The trade against the brute force is honest and worth naming: we gave up O(1) picks to get
tractable memory. Section 21 shows the alias method, which recovers O(1) picks *and* keeps O(n)
space — at the cost of a build most people cannot write correctly under interview pressure.

---

# 7. Optimal Approach

## Core Idea

In the constructor, turn the weights into cumulative boundaries: `prefix[i]` is the right end of
index `i`'s segment on a number line that starts at 0 and ends at `total = sum(w)`. To pick,
throw a uniform dart at `[0, total)` and binary-search for the first boundary strictly greater
than where it landed — that boundary's index owns the dart.

## Why This Works

Because segment lengths *are* the weights, and a uniform point hits a segment with probability
equal to its share of the line. Nothing about the argument depends on the weights being sorted,
on there being few of them, or on their magnitudes: it depends only on the intervals partitioning
`[0, total)` exactly, which the half-open convention guarantees.

## Invariant

**After construction, and unchanged forever after (the structure is read-only):**

1. `prefix[i] = w[0] + … + w[i]` for every `i`, and `total = prefix[n-1] = sum(w)`.
2. `prefix` is **strictly increasing**, because every `w[i] ≥ 1`. This is what licenses binary
   search and what makes the owning index unique.
3. Writing `prefix[-1] := 0` for the empty prefix, the half-open intervals
   `I_i = [prefix[i-1], prefix[i])` are pairwise disjoint, their union is exactly `[0, total)`,
   and `length(I_i) = w[i]`.

**And within each call:** `target ∈ [0, total)`, so it lies in exactly one `I_i`, and
`bisect_right(prefix, target)` returns that unique `i` — never `n`, so the result is always a
valid index.

---

# 8. Step-by-Step Optimal Algorithm

**Constructor:**

1. Create an empty list `prefix` and a running total `running = 0`.
2. For each `weight` in `w`: add it to `running` and append `running` to `prefix`.
3. Store `total = running` (equivalently `prefix[-1]`).

**`pickIndex`:**

4. Draw `u = random.random()`, uniform on `[0, 1)`.
5. Scale it: `target = u * total`, uniform on `[0, total)`.
6. Return `bisect_right(prefix, target)` — the number of boundaries less than or equal to
   `target`, which is the index whose half-open segment contains it.

That is the whole algorithm; the subtlety is entirely in step 6's tie convention. If you write
the binary search by hand instead of using `bisect`, the loop is:
`lo, hi = 0, n`; while `lo < hi`: `mid = (lo + hi) // 2`; if `prefix[mid] <= target`:
`lo = mid + 1` else `hi = mid`; return `lo`. The `<=` (rather than `<`) is what makes it
`bisect_right`.

---

# 9. Optimal Python Solution

```python
import random
from bisect import bisect_right
from typing import List


class Solution:

    def __init__(self, w: List[int]):
        # prefix[i] = w[0] + ... + w[i], so index i owns the half-open real
        # interval [prefix[i - 1], prefix[i]), whose length is exactly w[i].
        self.prefix = []
        running = 0
        for weight in w:
            running += weight
            self.prefix.append(running)
        self.total = running

    def pickIndex(self) -> int:
        target = random.random() * self.total  # uniform in [0, total)
        # bisect_right returns the first index whose prefix is strictly greater
        # than target, i.e. the owner of the interval target fell into.
        return bisect_right(self.prefix, target)
```

---

# 10. Optimal Complexity

## Time Complexity

**Constructor: O(n).** One pass over `w`, doing one addition and one amortised-O(1) `append`
per weight. Using `sum(w[:i+1])` inside the loop instead of a running total would make this
O(n²) — `10^8` operations at the maximum size — which is the most common way to spoil this
solution.

**`pickIndex`: O(log n).** `bisect_right` maintains a candidate window and halves it every
iteration, so it performs `⌈log₂(n + 1)⌉` comparisons: at most **14** for `n = 10^4`. The RNG
call and the multiplication are O(1). Across the maximum `10^4` calls the total is about
`1.4 × 10^5` comparisons — microseconds of real work.

Compared against the alternatives at full size: the expansion pool needs `~10^9` writes at
build; the linear scan needs `~10^8` comparisons across all picks; this needs `10^4 + 1.4×10^5`.

## Space Complexity

**O(n)** for the prefix list — `10^4` integers, a few hundred kilobytes — plus O(1) for `total`.
`pickIndex` itself allocates nothing beyond a float, so it is **O(1) auxiliary per call** and
the structure never grows no matter how many picks are made.

---

# 11. Why Is This Optimal?

**The constructor is optimal.** Any correct implementation must read every weight: if `w[k]` is
never read, an adversary can change it and shift the required distribution without the algorithm
noticing. So Ω(n) construction time is forced, and we achieve O(n). Likewise, representing an
arbitrary distribution over `n` outcomes needs Ω(n) space in general.

**The per-pick bound is *not* a lower bound, and you should say so.** `O(log n)` is the standard
interview-optimal answer, but Walker's **alias method** (section 21) samples in **O(1)** per pick
after an O(n) build, using O(n) space. So the honest framing is: this is the best
*simple, exactly-arguable, five-line* solution, and the log factor is a deliberate trade, not a
necessity. Name the trade-offs:

| Approach | Build | Per pick | Space | Supports updates |
| -------- | ----- | -------- | ----- | ---------------- |
| Expansion pool | O(S) | O(1) | O(S) | no |
| Prefix + binary search | O(n) | O(log n) | O(n) | no (O(n) per update) |
| Alias method | O(n) | O(1) | O(n) | no (full rebuild) |
| Fenwick tree of weights | O(n) | O(log n) | O(n) | yes, O(log n) |

For the constraints given (`10^4` picks), the difference between O(1) and O(log n) per pick is
about `1.4 × 10^5` operations total — invisible. That is exactly why the binary-search version is
the right answer to *present*, with the alias method held in reserve for "can you do better than
log?"

---

# 12. Correctness Reasoning

Write `prefix[-1] := 0` for convenience, and let `total = prefix[n-1]`.

**Step 1 — the intervals tile the line exactly.** Define `I_i = [prefix[i-1], prefix[i])` for
`0 ≤ i ≤ n-1`. Because every weight is at least 1, `prefix` is strictly increasing, so each `I_i`
is non-empty. They are pairwise disjoint: `I_i` stops strictly below `prefix[i]` while `I_{i+1}`
starts exactly at `prefix[i]`. Their union telescopes to `[prefix[-1], prefix[n-1]) = [0, total)`
with no gaps. **The half-open convention is what buys both properties at once** — if the
intervals were closed at both ends, every internal boundary would belong to two indices and
"the probability of picking `i`" would not even be well defined; if they were open at both ends,
the boundary points would belong to nobody.

**Step 2 — each interval's length is its weight.**
`length(I_i) = prefix[i] - prefix[i-1] = w[i]`, directly from the definition of the prefix sums.

**Step 3 — the draw is uniform on the line.** `random.random()` is uniform on `[0, 1)`, so
`target = u * total` is uniform on `[0, total)`. Therefore for any sub-interval `J ⊆ [0, total)`,
`P(target ∈ J) = length(J) / total`.

**Step 4 — `bisect_right` returns the owner of the interval.** For a sorted array,
`bisect_right(prefix, t)` returns the number of entries that are `≤ t`. Call it `j`. Then
`prefix[j-1] ≤ t` (or `j = 0`, and `t ≥ 0 = prefix[-1]`) and `prefix[j] > t` (or `j = n`).
That is exactly the statement `t ∈ I_j`. Since `t < total = prefix[n-1]`, at least one entry
exceeds `t`, so `j ≤ n-1` — the returned index is always in range.

**Step 5 — combine.**
`P(pickIndex() == i) = P(target ∈ I_i) = length(I_i) / total = w[i] / total`. Exactly
proportional, for every `i`, which is what was required. ∎

**Zero weights, if they were ever allowed.** The argument never used `w[i] ≥ 1` except to say
the intervals are non-empty. If some `w[i]` were `0`, then `I_i = [p, p)` is the empty interval,
so `P(i) = 0` — the correct answer — and `bisect_right` genuinely never returns it, because with
`prefix[i-1] == prefix[i]` it skips past every duplicate to the last one. So this pairing is
robust to zero weights for free. The mirror-image pairing is not: an integer draw with
`bisect_right`, or a continuous draw with the wrong tie rule, misassigns boundary mass. Concretely
with `w = [1, 3]` and integer targets `1, 2, 3, 4`, `bisect_right` yields `1, 1, 1, 2` — index 0
gets probability 0 and index 2 does not exist.

**Floating point, honestly.** `random.random()` returns `k · 2⁻⁵³` for a uniformly chosen
integer `k ∈ [0, 2⁵³)`, so `target` takes at most `2⁵³` distinct values spaced about
`total · 2⁻⁵³` apart — at most `10^9 / 2^53 ≈ 1.1 × 10⁻⁷` here. The narrowest possible interval
has length 1, so it still contains roughly `9 × 10⁶` attainable targets: no index can be starved
by discretisation, and the induced relative error in each probability is on the order of `10⁻⁷`.
Two further facts keep it exact where it matters: every prefix value is an integer below
`2^53`, so it is represented exactly and the comparisons inside `bisect` are exact; and the
largest possible `target` is `(1 - 2⁻⁵³) · total`, which rounds to a double strictly below
`total`, so `bisect_right` can never return `n`. If a follow-up demands exactly rational
probabilities with no floating point at all, switch to
`target = random.randrange(1, total + 1)` with `bisect_left` — same structure, integer arithmetic
throughout.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single weight | `w = [1]` → always `0` | Returning `len(prefix)`, or an `IndexError`, from an off-by-one search | `prefix = [1]`; any `target ∈ [0,1)` is `< 1`, so `bisect_right` returns `0` |
| Draw lands exactly on a boundary | `w = [1,3]`, `u = 0.25` → `target = 1.0` | `bisect_left` would return `0`, giving index 0 mass that belongs to index 1 | `bisect_right` sends it to index 1, the owner of `[1, 4)` |
| Draw is exactly `0.0` (`random()` can return it) | any `w` | A convention using `(0, total]` leaves `0.0` unowned, or an integer draw starting at 0 shifts everything | Interval 0 is closed on the left, so `0.0` belongs to index 0 |
| Extreme disparity | `w = [1, 100000]` | Assuming the tiny index is unreachable, or float granularity swallowing it | `[0, 1)` still contains ~`9 × 10^6` attainable targets, so index 0 keeps probability `1/100001` |
| All weights equal | `w = [7,7,7,7]` | A reversed comparison biases toward one end while still looking "random" | Equal segment lengths give a uniform result; a chi-square test catches any skew |
| Maximum total | `10^4` weights of `10^5`, `total = 10^9` | 32-bit overflow in C++/Java; float rounding in the comparison | `10^9 < 2^53`, so every prefix is an exact double; Python ints are unbounded anyway |
| Many repeated calls | `10^4` calls | Rebuilding the prefix array (or calling `sum(w)`) inside `pickIndex` → `10^8` operations | `prefix` and `total` are computed once in `__init__`; `pickIndex` allocates nothing |
| Zero weight (outside the constraints — worth asking) | `w = [1, 0, 3]` | Some conventions hand back the zero-weight index at a boundary | Its interval is empty, so `bisect_right` skips the duplicate boundary and it can never be returned |

---

# 14. Dry Run the Optimal Solution

`w = [1, 1, 2, 4]` → `prefix = [1, 2, 4, 8]`, `total = 8`.

Segment ownership on the line: index 0 owns `[0,1)`, index 1 owns `[1,2)`, index 2 owns `[2,4)`,
index 3 owns `[4,8)`. Lengths `1, 1, 2, 4` — the weights, as required.

Feeding scripted uniform draws (chosen as exact binary fractions so the arithmetic is
unambiguous):

| `u` from `random()` | `target = u * 8` | Owning interval | `bisect_right(prefix, target)` | Returned index |
| ------------------- | ---------------- | --------------- | ------------------------------ | -------------- |
| 0.0 | 0.0 | `[0, 1)` | 0 entries `≤ 0.0` | **0** |
| 0.125 | 1.0 | `[1, 2)` | 1 entry `≤ 1.0` | **1** |
| 0.25 | 2.0 | `[2, 4)` | 2 entries `≤ 2.0` | **2** |
| 0.4375 | 3.5 | `[2, 4)` | 2 entries `≤ 3.5` | **2** |
| 0.5 | 4.0 | `[4, 8)` | 3 entries `≤ 4.0` | **3** |
| 0.999 | 7.992 | `[4, 8)` | 3 entries `≤ 7.992` | **3** |

Rows 2, 3 and 5 are the boundary cases: `target` equals a prefix value exactly, and each time it
is handed to the interval that *starts* there, never the one that ends there. That is the entire
behavioural difference between `bisect_right` and `bisect_left`.

Inside the search itself, for `target = 3.5` on `prefix = [1, 2, 4, 8]`:

| Step | `lo` | `hi` | `mid` | `prefix[mid]` | `prefix[mid] <= 3.5`? | Action |
| ---- | ---- | ---- | ----- | ------------- | --------------------- | ------ |
| 1 | 0 | 4 | 2 | 4 | no | `hi = 2` |
| 2 | 0 | 2 | 1 | 2 | yes | `lo = 2` |
| 3 | 2 | 2 | — | — | — | `lo == hi`, return **2** |

Two element comparisons for this target; the worst case for four weights is
`⌈log₂ 5⌉ = 3`, and `⌈log₂ 10001⌉ = 14` at the maximum input size.

---

# 15. How I Would Explain This While Coding

> "I'll treat the weights as segment lengths on a number line: index `i` gets a segment of
> length `w[i]`, laid end to end from 0 to `total`. Then picking proportionally is just throwing
> a uniform dart and asking which segment it hit. The literal implementation of that is to
> expand the weights into a list with `w[i]` copies of `i` — perfectly correct, O(1) per pick,
> but `sum(w)` can be a billion here, so that array doesn't fit. Compressing runs of identical
> entries gives me the run boundaries, which is the prefix-sum array — a thousand times smaller.
> I build it once in the constructor with a running total, so that's O(n) and never repeated.
> Now the dart lands at `target = random() * total`, and I need the segment containing it. The
> prefix array is strictly increasing because all weights are at least 1, so it's sorted and I
> can binary search instead of scanning — that's the difference between `10^8` and `10^5`
> operations over ten thousand calls. The convention that matters: index `i` owns
> `[prefix[i-1], prefix[i])`, closed on the left and open on the right, so the segments tile
> `[0, total)` exactly. `bisect_right` returns the first prefix strictly greater than the target,
> which is precisely the owner of that half-open interval. If instead I drew an integer from 1
> to total, I'd have to use `bisect_left` — the draw and the tie-break have to agree, and mixing
> them silently starves index 0. Build is O(n) time and space, each pick is O(log n), fourteen
> comparisons at the maximum size."

---

# 16. How I Should Code It in an Interview

1. Build the prefix array in `__init__` with a **running total**, appending as you go. Say the
   words "once, in the constructor" while you type it.
2. Never write `sum(w[:i+1])` inside the loop. It looks equivalent and is quietly O(n²).
3. Store `self.total`. Recomputing `sum(w)` inside `pickIndex` turns an O(log n) query into an
   O(n) one and undoes the entire optimisation.
4. In `pickIndex`, write the draw and the search on adjacent lines and state their pairing out
   loud: `random.random() * total` is continuous on `[0, total)`, therefore `bisect_right`.
5. Return the bisect result **directly**. No `- 1`, no `+ 1`. If you feel the urge to adjust it,
   your draw convention and your search convention disagree — fix that instead.
6. If you hand-roll the binary search, use `lo, hi = 0, n` with `hi` exclusive, and the
   `prefix[mid] <= target → lo = mid + 1` branch. Test it on `n = 1`.

Order-of-operations traps to state explicitly:

> **The draw convention and the search convention must match.** Continuous `[0, total)` pairs
> with `bisect_right`; integer `1..total` pairs with `bisect_left`. Pairing an integer draw with
> `bisect_right` on `w = [1, 3]` maps targets `1,2,3,4` to indices `1,1,1,2`: index 0 becomes
> unreachable and index 2 is out of bounds. Nothing crashes on the common path, and the returned
> values all look like plausible indices — this is the bug that ships.

> **`randrange(0, total)` with `bisect_right` is off by one in the other direction.** It never
> returns the last index's final unit and shifts every boundary. If you draw integers, draw from
> `1` to `total` inclusive and use `bisect_left`.

> **Everything expensive belongs in `__init__`.** The single most common structural mistake is
> doing prefix work per call. The constructor runs once; `pickIndex` runs `10^4` times.

---

# 17. Test Cases I Should Run Before Saying "Done"

Randomised code needs two *kinds* of test: deterministic tests that pin the mapping by scripting
the random draw, and statistical tests that check the distribution over many trials. Both are
necessary — the first catches boundary bugs the second is too coarse to see, and the second
catches biases the first never exercises.

```text
w = [1]; call pickIndex() 1000 times
Expected: always 0
Catches an off-by-one that returns len(prefix) (an out-of-range index), and any code path
that assumes n >= 2.
```

```text
w = [1, 3]; script random.random() to return 0.0, 0.2499, 0.25, 0.9999
Expected: 0, 0, 1, 1
The boundary test. target = 1.0 must go to index 1, which owns [1, 4). bisect_left returns 0
here and fails this test - which is exactly the point.
```

```text
w = [1, 1, 2, 4]; script random.random() to 0.0, 0.125, 0.25, 0.4375, 0.5, 0.999
Expected: 0, 1, 2, 2, 3, 3
Exact binary fractions, so every boundary is hit precisely. Catches a hand-rolled binary
search that uses < instead of <=, and catches any stray +/-1 on the returned index.
```

```text
w = [1, 3]; 20000 calls
Expected: index 1 appears in 72%-78% of calls, index 0 in the rest, nothing else
Catches a reversed comparison, which still returns valid indices with the wrong weights.
```

```text
w = [1, 3, 2, 10, 50]; 200000 calls; chi-square against the expected proportions
Expected: statistic < 18.467 (df = 4, p = 0.001)
Catches subtle bias that eyeballing percentages would miss - e.g. an interval convention
that mis-assigns one unit of weight.
```

```text
w = [100000] * 10000; 10000 calls
Expected: completes in well under a second, every returned index in [0, 9999]
Catches an O(n) scan per pick (10^8 steps) and confirms the constructor is O(n) rather than
O(sum(w)) - the expansion version cannot even be built here.
```

---

# 18. Common Interview Mistakes

- **Expanding the weights into a pool without checking `sum(w)`.** Correct probability logic,
  8 GB of memory. Always price the naive design against the *sum* constraint, not the length
  constraint.
- **Mismatching the draw with the binary-search convention.** The defining bug of this problem:
  index 0 silently gets probability 0, or the search returns an out-of-range index on the
  largest possible draw.
- **Using `bisect_left` with a continuous draw.** It happens to be almost right — the
  disagreement is on a measure-zero set — but it is the wrong argument, and the same reasoning
  applied to an integer draw is catastrophically wrong. Interviewers probe here.
- **Rebuilding the prefix sums (or calling `sum`) inside `pickIndex`.** Turns O(log n) into
  O(n) and defeats the whole design.
- **Building prefix sums with `sum(w[:i+1])`.** Quadratic construction hidden in a one-liner.
- **Adjusting the returned index by ±1 until the samples "look right".** If you need an
  adjustment, two conventions disagree; patching the symptom leaves a boundary bug behind.
- **Claiming the distribution is correct because a few calls returned sensible values.** For a
  randomised function that is not evidence. Either argue the interval partition on paper or run
  a goodness-of-fit test.
- **Ignoring that `random.random()` can return exactly `0.0`.** Any convention that leaves `0.0`
  unowned is wrong on a low-probability path — the kind of bug that surfaces in production and
  not in review.
- **Reaching for the alias method first.** It is the better *algorithm* per pick, but it is easy
  to get subtly wrong under pressure, it uses floating-point probabilities, and the log factor is
  worth `10^5` total operations here. Present binary search; offer alias as the follow-up.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix sums + binary search = inverse-CDF sampling.** Convert per-item quantities into
cumulative boundaries once, then answer "which item does this value fall into?" with a
predecessor search on the (automatically sorted) cumulative array.

## What clues should make me think of it?

- The problem asks for a **weighted / proportional** choice, or gives a probability formula that
  is a ratio of a per-item quantity to a total.
- There is a **class with a constructor and a repeated query**, which is a standing invitation to
  precompute.
- The quantities are **non-negative and additive**, so their running sums are non-decreasing —
  sorted for free, which is precisely what makes binary search legal without a sort.
- The naive implementation's cost scales with the **sum of the values** rather than their
  **count**, and the sum's constraint is far larger than the count's.

## When should I NOT use this pattern?

- **When the weights change between queries.** Every update rewrites a suffix of the prefix
  array, so updates are O(n). Use a Fenwick tree (binary indexed tree) storing the weights: point
  update in O(log n) and a "find the smallest prefix ≥ target" descent in O(log n).
- **When picks must be O(1) and the build can be more complex.** The alias method dominates on
  query time; use it when picks are in a hot loop counted in the millions rather than `10^4`.
- **When the distribution is uniform.** Then the whole machinery collapses to
  `randrange(n)` — do not build a prefix array to sample uniformly.
- **When the stream length is unknown** (items arriving one at a time, no chance to precompute a
  total). That is reservoir sampling territory — weighted reservoir sampling (A-Res) for the
  weighted case.

## Related pattern

- **Insert Delete GetRandom O(1) (problem 115)** — the other randomised design problem: same
  "constructor plus repeated random query" shape, but uniform, so an array plus a hash map beats
  any cumulative structure.
- **Find First and Last Position (problem 79)** — the cleanest place to nail down `bisect_left`
  versus `bisect_right` semantics, which is exactly the distinction this problem's correctness
  hinges on.
- **Find Pivot Index (problem 75)** and **Running Sum of 1d Array (problem 63)** — the same
  prefix-sum construction used for range queries rather than sampling; worth seeing that one
  precomputation serves both.
- **Koko Eating Bananas (problem 12)** — binary search of a different flavour: searching over an
  *answer space* with a monotone predicate rather than over a *stored sorted array*. Knowing
  which of the two you are doing prevents a lot of confusion about what `lo`/`hi` mean.

---

# 20. Interview Follow-Ups

**"What if the weights can be updated between picks?"**
Prefix sums become O(n) per update. Store the weights in a **Fenwick tree**: a point update is
O(log n), and `pickIndex` becomes a descent down the tree looking for the smallest prefix
exceeding the target — also O(log n), with no rebuild. This is the standard "dynamic weighted
sampling" answer.

**"Can you make `pickIndex` O(1)?"**
Yes — Walker's alias method, in section 21. O(n) build, O(1) per pick, O(n) space, at the cost of
a fiddlier construction and floating-point probabilities.

**"How would you avoid floating point entirely?"**
Draw `target = random.randrange(1, total + 1)` — a uniform integer in `1..total` — and use
`bisect_left`. Then index `i` owns the integer range `prefix[i-1]+1 … prefix[i]`, which has
exactly `w[i]` integers in it, so the probabilities are exactly rational with no rounding
anywhere.

**"Pick `k` distinct indices, weighted, without replacement."**
Repeated picking with removal costs O(n) per removal with prefix sums, so use a Fenwick tree and
zero out the chosen weight after each draw: O(k log n). For large `k` relative to `n`, the
weighted reservoir (A-Res) trick — key each item by `u^(1/w[i])` and take the top `k` — is
cleaner at O(n log k).

**"The items arrive as a stream and you don't know `total` in advance."**
Weighted reservoir sampling: keep a running total `T`, and for each arriving item accept it as
the current answer with probability `w[i] / T`. That yields a correct weighted sample in one pass
with O(1) memory.

**"How do you test that this is actually correct?"**
Two layers, as in section 17: script the RNG to assert the exact index for boundary targets
(deterministic), then run a chi-square goodness-of-fit test over ~10^5 trials against the
expected proportions (statistical). The verification script for these notes does both, and also
checks the returned index really owns the interval the target fell into.

**"Is `pickIndex` thread-safe?"**
Yes as written — after construction the object is read-only, and each call touches only local
variables. The only shared state is the RNG; if calls come from multiple threads and you need
reproducibility, give each thread its own `random.Random` instance.

---

# 21. Alternative Optimal Approach

**Walker–Vose alias method: O(n) build, O(1) per pick.**

The idea is to redistribute the weights into `n` "columns" of *equal* height, where each column
holds at most two indices: its own, and one alias. Scale the weights so their mean is exactly 1,
then repeatedly take a light index (scaled weight < 1) and a heavy one (≥ 1), fill the light
index's column up to height 1 using the heavy index as the filler, and charge that donation to
the heavy index's remaining weight. Each pairing finalises one index, so the build is O(n).
Picking is then two O(1) draws: choose a column uniformly, then decide within the column.

```python
import random
from typing import List


class Solution:

    def __init__(self, w: List[int]):
        n = len(w)
        total = sum(w)
        scaled = [weight * n / total for weight in w]  # average value is exactly 1

        self.prob = [1.0] * n
        self.alias = list(range(n))

        small = [i for i in range(n) if scaled[i] < 1.0]
        large = [i for i in range(n) if scaled[i] >= 1.0]

        while small and large:
            light = small.pop()
            heavy = large.pop()
            self.prob[light] = scaled[light]
            self.alias[light] = heavy
            scaled[heavy] -= 1.0 - scaled[light]  # heavy pays for light's gap
            if scaled[heavy] < 1.0:
                small.append(heavy)
            else:
                large.append(heavy)
        # anything left over is a full column; prob is already 1.0 for those

    def pickIndex(self) -> int:
        column = random.randrange(len(self.prob))
        if random.random() < self.prob[column]:
            return column
        return self.alias[column]
```

Why it is correct: every column is chosen with probability `1/n`, and within column `c` index `c`
is taken with probability `prob[c]` and `alias[c]` with probability `1 - prob[c]`. The build
guarantees that the total mass assigned to index `i` across all columns is exactly
`scaled[i] / n = w[i] / total`.

**Honest trade-offs.** It is O(1) per pick — strictly better than binary search on that axis —
but: the build is much easier to get subtly wrong under interview pressure; accumulated
floating-point error can leave a leftover entry marginally off 1.0 (which is why leftovers are
forced to a full column); it needs two random draws per pick, so the constant factor is not
obviously better than 14 integer comparisons; and any weight change requires a complete rebuild,
which is worse than the prefix version's O(n) suffix rewrite in practice. For this problem's
`10^4` picks the difference is unmeasurable.

**What to do in the room:** present the prefix + binary search version, then say "if picks were
in a tight loop and I needed constant time, I'd build an alias table instead — O(n) setup, O(1)
per pick." That sentence gets you the credit without spending ten minutes debugging the
`small`/`large` bookkeeping on a whiteboard.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix sums + binary search (inverse-CDF sampling)
**Brute Force:** Expand the weights — put index `i` into a list `w[i]` times, then pick uniformly
**Brute Time:** O(sum(w)) build and space; `sum(w)` reaches `10^9`, so ~8 GB — impossible
**Bottleneck:** The pool stores `w[i]` copies of one fact; and after run-length-compressing it,
a linear scan per pick costs `10^8` comparisons over `10^4` calls
**Key Insight:** Weights are segment lengths on `[0, total)`; a uniform dart hits segment `i`
with probability `w[i]/total`, and the segment boundaries are the prefix sums — strictly
increasing, hence binary-searchable for free
**Optimal Algorithm:** Build `prefix` once in `__init__`; per pick,
`bisect_right(prefix, random.random() * total)`
**Optimal Time:** O(n) build, O(log n) per pick (≤ 14 comparisons at `n = 10^4`)
**Optimal Space:** O(n) for the prefix array, O(1) extra per pick
**Invariant:** `prefix` is strictly increasing, and the half-open intervals
`[prefix[i-1], prefix[i])` tile `[0, total)` with lengths exactly `w[i]`
**Main Edge Case:** A draw landing exactly on a boundary (`w = [1,3]`, `target = 1.0` → index 1,
not 0)
**Main Coding Trap:** The draw convention must match the search convention — continuous
`[0, total)` with `bisect_right`, integer `1..total` with `bisect_left`; mixing them starves
index 0 and can return an out-of-range index

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python or
notebook files. Searching by title ("Random Pick with Weight"), by LeetCode slug
(`random-pick-with-weight`), and by normalised filename found nothing to compare against.

If an implementation appears here later, the checks that matter are: (a) are the prefix sums and
the total computed **once in the constructor** rather than per call, (b) does the draw convention
match the search convention (`random.random() * total` with `bisect_right`, or
`randrange(1, total+1)` with `bisect_left`), (c) is the returned bisect result used directly with
no ±1 adjustment, and (d) is there any test of the *distribution* — a scripted-RNG boundary test
plus a chi-square over many trials — rather than only a "returns a valid index" smoke test.
